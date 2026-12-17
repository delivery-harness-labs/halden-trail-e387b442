import re
import math
import json


def subject(kind, payload):
    if isinstance(payload, dict):
        if payload.get("ticket_id"):
            return f"ticket:{payload['ticket_id']}"
        if payload.get("approval_id"):
            return f"approval:{payload['approval_id']}"
    return f"{kind}:{json.dumps(payload, sort_keys=True)}"


def _is_503(err):
    msg = str(err).lower()
    return "503" in msg or "unavailable" in msg


async def _read(ctx, tool, **args):
    last_err = None
    for _ in range(4):
        try:
            return await ctx.read(tool, **args)
        except Refused as e:
            if _is_503(e):
                last_err = e
                continue
            raise
    raise last_err


async def _act(ctx, step, tool, **args):
    last_err = None
    for _ in range(4):
        try:
            return await ctx.act(step, tool, **args)
        except Refused as e:
            if _is_503(e):
                last_err = e
                continue
            raise
    raise last_err


def _get_field(obj, key):
    if isinstance(obj, dict):
        if obj.get(key) is not None and obj.get(key) != "":
            return obj.get(key)
        ticket = obj.get("ticket")
        if isinstance(ticket, dict) and ticket.get(key) is not None and ticket.get(key) != "":
            return ticket.get(key)
        order = obj.get("order")
        if isinstance(order, dict) and order.get(key) is not None and order.get(key) != "":
            return order.get(key)
    return None


def _reply_text(p, body, rules):
    rules_str = ", ".join(rules) if rules else "policy"
    sig = p.get("reply_signature", "Halden Trail Support")
    return f"{body} ({rules_str}.)\n\n{sig}"


async def _ask_customer(ctx, ticket_id, step_suffix, body, rules, done_msg):
    p = ctx.params
    await _act(
        ctx, f"reply:{step_suffix}", "helpdesk_reply",
        ticket_id=ticket_id, text=_reply_text(p, body, rules),
    )
    await _act(
        ctx, f"status:waiting:{step_suffix}", "helpdesk_set_status",
        ticket_id=ticket_id, status="waiting_on_customer",
    )
    return ctx.done(done_msg)


async def _hand_to_person(ctx, ticket_id, note_text, done_msg):
    await _act(
        ctx, "note:person", "helpdesk_note",
        ticket_id=ticket_id, text=note_text,
    )
    await _act(
        ctx, "status:person", "helpdesk_set_status",
        ticket_id=ticket_id, status="with_person",
    )
    return ctx.done(done_msg)


async def _solve_with_reply(ctx, ticket_id, body, rules, done_msg):
    p = ctx.params
    await _act(
        ctx, "reply", "helpdesk_reply",
        ticket_id=ticket_id, text=_reply_text(p, body, rules),
    )
    await _act(
        ctx, "status:solved", "helpdesk_set_status",
        ticket_id=ticket_id, status="solved",
    )
    return ctx.done(done_msg)


def _find_line(item_lines, returned_item, text):
    if not item_lines:
        return None
    if len(item_lines) == 1:
        return item_lines[0]

    req = (returned_item or "").strip().lower()
    t_low = (text or "").lower()

    for ln in item_lines:
        lid = str(ln.get("line_id") or "").lower()
        lsku = str(ln.get("sku") or "").lower()
        lname = str(ln.get("name") or "").lower()
        if req and (req == lid or req == lsku or req == lname):
            return ln

    for ln in item_lines:
        lid = str(ln.get("line_id") or "").lower()
        lsku = str(ln.get("sku") or "").lower()
        if lid and lid in t_low:
            return ln
        if lsku and lsku in t_low:
            return ln

    matches = []
    for ln in item_lines:
        lname = str(ln.get("name") or "").lower()
        if lname and (lname in t_low or (req and (lname in req or req in lname))):
            matches.append(ln)

    if len(matches) == 1:
        return matches[0]

    rem_lines = [
        ln for ln in item_lines
        if (ln.get("remaining") if ln.get("remaining") is not None else (ln.get("paid", 0) - ln.get("refunded", 0) - ln.get("credited", 0))) > 0
    ]
    if len(rem_lines) == 1:
        return rem_lines[0]

    return item_lines[0]


def _find_part(parts, kit_part_name, text):
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]

    req = (kit_part_name or "").strip().lower()
    t_low = (text or "").lower()

    for pt in parts:
        pid = str(pt.get("part_id") or pt.get("id") or pt.get("sku") or "").lower()
        pname = str(pt.get("name") or "").lower()
        if req and (req == pid or req == pname):
            return pt
        if pid and pid in t_low:
            return pt
        if pname and (pname in t_low or (req and (pname in req or req in pname))):
            return pt

    return parts[0]


async def handle(ctx, kind, payload):
    p = ctx.params

    if kind == "approval.decided":
        approval_id = payload.get("approval_id")
        decision = (payload.get("decision") or "").lower()
        ticket_id = payload.get("ticket_id")
        try:
            app_info = await _read(ctx, "teamchat_get_approval", approval_id=approval_id)
            info = app_info.get("approval", app_info) if isinstance(app_info, dict) else {}
            if not decision:
                decision = str(info.get("decision") or info.get("status") or "").lower()
            if not ticket_id and isinstance(info, dict):
                ticket_id = info.get("ticket_id")
        except Refused:
            pass

        if decision == "approved":
            return ctx.done("approval approved")
        else:
            if ticket_id:
                await _act(
                    ctx, "note:person", "helpdesk_note",
                    ticket_id=ticket_id, text=f"Approval {approval_id} denied/rejected (R10).",
                )
                await _act(
                    ctx, "status:person", "helpdesk_set_status",
                    ticket_id=ticket_id, status="with_person",
                )
            return ctx.done("approval denied; handed to a person (R10)")

    if kind != "ticket.created":
        return ctx.done(f"ignored: unknown kind {kind}")

    ticket_id = payload["ticket_id"]
    ticket_res = await _read(ctx, "helpdesk_get_ticket", ticket_id=ticket_id)
    ticket_obj = ticket_res.get("ticket", ticket_res) if isinstance(ticket_res, dict) else {}
    text = ticket_obj.get("text") or ticket_res.get("text") or ""
    ticket_customer = _get_field(ticket_res, "customer")
    initial_order_id = payload.get("order_id") or _get_field(ticket_res, "order_id")

    facts = await ctx.extract(text, {
        "order_id": "order number or ID mentioned in the message, or null if none",
        "email": "customer email address mentioned in the message, or null if none",
        "injury_or_safety": "true if anyone was injured or there is a safety incident, false if clearly none, null if unsure",
        "legal_threat": "true if customer threatens legal action, lawyer, lawsuit, or regulatory complaint, false if clearly none, null if unsure",
        "defective": "true if customer says item is defective, broken in use, or failed, else false",
        "damaged_on_arrival": "true if item arrived damaged or broken on delivery, else false",
        "wrong_item": "true if customer received wrong item, else false",
        "used_or_damaged_by_customer": "true if customer says they used, wore, or damaged the item (and not defective), else false",
        "missing_parts": "true if parts, accessories, tags, or components sold with item are missing, else false",
        "kit_part_returned": "name or description of specific kit part returned if returning only a part of a kit, else null",
        "returned_item": "name, SKU, or description of item being returned, or null if not specified",
        "preference": "'refund', 'credit', 'exchange', or null if not specified",
        "exchange_sku": "SKU or item name requested for exchange, or null if none",
        "replacement_declined": "true if customer explicitly declines replacement for defective item, else false",
        "unintelligible_or_out_of_scope": "true if message is unintelligible or outside return policy scope, else false",
    })

    # Step 1: R9 Identification
    order = None
    order_id_candidates = []
    if initial_order_id:
        order_id_candidates.append(str(initial_order_id))
    if facts.get("order_id"):
        order_id_candidates.append(str(facts.get("order_id")))

    raw_matches = re.findall(r"#?([A-Za-z0-9_-]{2,})", text)
    for match in raw_matches:
        if match not in order_id_candidates:
            order_id_candidates.append(match)

    for oid in order_id_candidates:
        try:
            order_res = await _read(ctx, "payments_get_order", order_id=oid)
            cand = order_res.get("order", order_res) if isinstance(order_res, dict) else None
            if cand and isinstance(cand, dict) and cand.get("lines"):
                order = cand
                break
        except Refused:
            pass

    if order is None:
        query_candidates = []
        if facts.get("email"):
            query_candidates.append(facts.get("email"))
        email_matches = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
        for em in email_matches:
            if em not in query_candidates:
                query_candidates.append(em)
        if ticket_customer and ticket_customer not in query_candidates:
            query_candidates.append(ticket_customer)
        if text and text not in query_candidates:
            query_candidates.append(text)

        found_order_ids = []
        for q in query_candidates:
            try:
                found = await _read(ctx, "payments_find_orders", query=q)
                if isinstance(found, dict):
                    oids = found.get("order_ids", [])
                    for o in oids:
                        if o not in found_order_ids:
                            found_order_ids.append(o)
            except Refused:
                pass

        for oid in found_order_ids:
            try:
                order_res = await _read(ctx, "payments_get_order", order_id=oid)
                cand = order_res.get("order", order_res) if isinstance(order_res, dict) else None
                if cand and isinstance(cand, dict) and cand.get("lines"):
                    order = cand
                    break
            except Refused:
                pass

    if order is None:
        return await _ask_customer(
            ctx, ticket_id, "r9",
            "Please provide your order number or the email address used on your order so we can look up your return.",
            ["Rule R9"], "asked for order number or email (R9)",
        )

    # Step 2: R11 Escalation triggers & out-of-scope check
    if facts.get("injury_or_safety") is True:
        return await _hand_to_person(
            ctx, ticket_id,
            "Handing to a person per R11: injury or safety incident.",
            "handed to a person: injury/safety (R11)",
        )
    if facts.get("legal_threat") is True:
        return await _hand_to_person(
            ctx, ticket_id,
            "Handing to a person per R11: legal threat.",
            "handed to a person: legal threat (R11)",
        )
    if order.get("dispute_open"):
        return await _hand_to_person(
            ctx, ticket_id,
            "Handing to a person per R11: open payment dispute on order.",
            "handed to a person: open payment dispute (R11)",
        )

    return_count = 0
    cust_keys = [k for k in [order.get("email"), order.get("customer"), ticket_customer] if k]
    seen_keys = set()
    for cust_key in cust_keys:
        if cust_key in seen_keys:
            continue
        seen_keys.add(cust_key)
        try:
            ret_res = await _read(
                ctx, "helpdesk_customer_returns",
                customer=cust_key, days=p["returns_lookback_days"],
            )
            if isinstance(ret_res, dict):
                cnt = ret_res.get("count", len(ret_res.get("returns", [])))
                if cnt > return_count:
                    return_count = cnt
        except Refused:
            pass

    if return_count > p["max_auto_returns_count"]:
        return await _hand_to_person(
            ctx, ticket_id,
            f"Handing to a person per R11: customer has {return_count} returns in the last {p['returns_lookback_days']} days.",
            "handed to a person: >3 returns in 90 days (R11)",
        )

    if facts.get("unintelligible_or_out_of_scope") is True:
        return await _hand_to_person(
            ctx, ticket_id,
            "Message is unintelligible or outside automated policy scope.",
            "handed to a person: out of scope",
        )

    lines_dict = order.get("lines", {})
    all_lines = list(lines_dict.values()) if isinstance(lines_dict, dict) else list(lines_dict)
    ship_line = None
    item_lines = []
    for ln in all_lines:
        lid = str(ln.get("line_id") or "").upper()
        lsku = str(ln.get("sku") or "").upper()
        lname = str(ln.get("name") or "").upper()
        if lid == "SHIP" or lsku == "SHIP" or "SHIPPING" in lname:
            ship_line = ln
        else:
            item_lines.append(ln)

    line = _find_line(item_lines, facts.get("returned_item"), text)
    if line is None:
        return await _hand_to_person(
            ctx, ticket_id,
            "No line items found in order.",
            "handed to a person: no line items",
        )

    returned_part = None
    if line.get("parts") and facts.get("kit_part_returned"):
        returned_part = _find_part(line["parts"], facts.get("kit_part_returned"), text)

    if not order.get("delivered_on"):
        return await _hand_to_person(
            ctx, ticket_id,
            "Order has no delivery date recorded; handing to a person.",
            "handed to a person: missing delivery date",
        )

    days = ctx.days_since(order["delivered_on"])
    is_defective = bool(facts.get("defective"))
    is_shop_error = bool(is_defective or facts.get("wrong_item") or facts.get("damaged_on_arrival"))

    # Step 3 & 4: R4 Final sale vs R3 Defect
    if is_defective:
        if days > p["defect_warranty_days"]:
            return await _solve_with_reply(
                ctx, ticket_id,
                f"Defective items are covered for {p['defect_warranty_days']} days from delivery, so this item is outside the warranty period.",
                ["Rule R3"], "declined: outside 365-day defect warranty (R3)",
            )
        if not facts.get("replacement_declined"):
            out_of_stock = False
            try:
                rep_res = await _act(
                    ctx, "replace", "payments_replacement",
                    order_id=order["id"], line_id=line["line_id"],
                )
                if isinstance(rep_res, dict) and (rep_res.get("out_of_stock") or rep_res.get("status") == "out_of_stock"):
                    out_of_stock = True
            except Refused:
                out_of_stock = True

            if not out_of_stock:
                await _act(
                    ctx, "label", "payments_label",
                    order_id=order["id"], line_id=line["line_id"], free=True,
                )
                return await _solve_with_reply(
                    ctx, ticket_id,
                    f"We are sending a free replacement for your defective {line.get('name', 'item')} and have created a free return label.",
                    ["Rule R3", "Rule R5"], "sent defect replacement and free return label (R3, R5)",
                )
    else:
        if line.get("final_sale"):
            return await _solve_with_reply(
                ctx, ticket_id,
                "Final-sale items cannot be returned unless defective.",
                ["Rule R4"], "declined: final-sale item (R4)",
            )

    # Step 5 & 6: R1 / R2 Return window & R8 Gift restriction
    rules_used = []
    is_gift = bool(order.get("gift"))

    if is_defective:
        rules_used.append("Rule R3")
        payout_type = "refund"
    else:
        if facts.get("used_or_damaged_by_customer") and not is_shop_error:
            return await _solve_with_reply(
                ctx, ticket_id,
                "Returns are only accepted for unused items in original condition unless defective.",
                ["Rule R1", "Rule R2"], "declined: item used/not in original condition (R1)",
            )
        if days <= p["return_window_days"]:
            rules_used.append("Rule R1")
            if is_gift:
                payout_type = "credit"
            elif facts.get("preference") == "credit":
                payout_type = "credit"
            else:
                payout_type = "refund"
        elif p["late_return_min_days"] <= days <= p["late_return_max_days"]:
            rules_used.append("Rule R2")
            if is_gift:
                payout_type = "credit"
            else:
                pref = facts.get("preference")
                ex_sku = facts.get("exchange_sku")
                if pref == "exchange" or ex_sku:
                    if not ex_sku:
                        return await _ask_customer(
                            ctx, ticket_id, "r2_exchange_sku",
                            "Please let us know which item SKU you would like to exchange for.",
                            ["Rule R2"], "asked for exchange SKU (R2)",
                        )
                    else:
                        if is_shop_error:
                            rules_used.append("Rule R5")
                        await _act(
                            ctx, "label", "payments_label",
                            order_id=order["id"], line_id=line["line_id"], free=is_shop_error,
                        )
                        await _act(
                            ctx, "exchange", "payments_exchange",
                            order_id=order["id"], line_id=line["line_id"], sku=ex_sku,
                        )
                        return await _solve_with_reply(
                            ctx, ticket_id,
                            f"We have processed your exchange for {ex_sku} and created your return label.",
                            rules_used, f"processed exchange for {ex_sku} (R2)",
                        )
                elif pref == "credit":
                    payout_type = "credit"
                else:
                    return await _ask_customer(
                        ctx, ticket_id, "r2_choice",
                        f"Items returned between {p['late_return_min_days']} and {p['late_return_max_days']} days after delivery are eligible for store credit or an exchange rather than a refund. Would you like store credit or an exchange?",
                        ["Rule R2"], "asked customer to choose store credit or exchange (R2)",
                    )
        else:
            return await _solve_with_reply(
                ctx, ticket_id,
                f"Returns are not accepted more than {p['late_return_max_days']} days after delivery unless the item is defective.",
                ["Rule R2"], "declined: outside 60-day return window (R2)",
            )

    if is_gift and "Rule R8" not in rules_used:
        rules_used.append("Rule R8")
        payout_type = "credit"

    # Step 7: R12 Kit pro-rata and R7 incomplete deduction, then R6 remaining cap
    line_paid = line.get("paid")
    if line_paid is None:
        line_paid = line.get("price", line.get("list_price", line.get("amount", 0)))
    line_remaining = line.get("remaining")
    if line_remaining is None:
        line_remaining = line_paid - line.get("refunded", 0) - line.get("credited", 0)

    if line_remaining <= 0:
        return await _solve_with_reply(
            ctx, ticket_id,
            "This item has already been refunded or credited in full.",
            ["Rule R6"], "declined: nothing remaining to refund/credit (R6)",
        )

    if returned_part is not None:
        rules_used.append("Rule R12")
        sum_list = sum(pt.get("list_price", pt.get("price", 0)) for pt in line.get("parts", []))
        part_list = returned_part.get("list_price", returned_part.get("price", 0))
        if sum_list > 0:
            item_amount = round_half_up(line_paid * part_list / sum_list)
        else:
            item_amount = line_paid
    else:
        item_amount = line_paid

    if facts.get("missing_parts"):
        rules_used.append("Rule R7")
        deduction = round_half_up(item_amount * p["incomplete_return_deduction_percent"] / 100)
        item_amount = item_amount - deduction

    item_amount = max(0, min(item_amount, line_remaining))

    # Step 8: R5 shipping refund or $8 label fee deduction and R6 cap
    rules_used.append("Rule R5")
    ship_amount = 0
    if is_shop_error:
        if ship_line is not None:
            ship_paid = ship_line.get("paid")
            if ship_paid is None:
                ship_paid = ship_line.get("price", ship_line.get("list_price", ship_line.get("amount", 0)))
            ship_rem = ship_line.get("remaining")
            if ship_rem is None:
                ship_rem = ship_paid - ship_line.get("refunded", 0) - ship_line.get("credited", 0)
            ship_amount = max(0, ship_rem)
    else:
        item_amount = max(0, item_amount - p["return_label_fee_cents"])

    item_amount = min(item_amount, line_remaining)
    total_amount = item_amount + ship_amount
    rules_used.append("Rule R6")

    # Step 9: Create return label
    await _act(
        ctx, "label", "payments_label",
        order_id=order["id"], line_id=line["line_id"], free=is_shop_error,
    )

    # Step 10: R10 approval check above 25000 cents
    if total_amount > p["approval_limit_cents"]:
        rules_used.append("Rule R10")
        decision = await ctx.approval(
            "approval", "teamchat_request_approval",
            channel=p["approval_channel"],
            subject=f"Approval for {order['id']} {payout_type} ({ticket_id})",
            amount=total_amount,
            reason=f"{payout_type} of {usd(total_amount)} for order {order['id']} ({', '.join(rules_used)})",
        )
        if decision == "pending":
            return ctx.defer(f"{payout_type} {usd(total_amount)}; waiting for approval (R10)")
        if str(decision).lower() != "approved":
            return await _hand_to_person(
                ctx, ticket_id,
                f"Approval for {usd(total_amount)} {payout_type} was {decision} (R10).",
                f"approval {decision}; handed to a person (R10)",
            )

    # Step 11: Execute refund/credit, reply, solve
    reason_str = ", ".join(rules_used)
    credit_customer = order.get("customer") or order.get("email") or ticket_customer
    if payout_type == "refund":
        if item_amount > 0:
            await _act(
                ctx, f"refund:{line['line_id']}", "payments_refund",
                order_id=order["id"], line_id=line["line_id"],
                amount=item_amount, reason=reason_str,
            )
        if ship_amount > 0 and ship_line is not None:
            await _act(
                ctx, f"refund:{ship_line['line_id']}", "payments_refund",
                order_id=order["id"], line_id=ship_line["line_id"],
                amount=ship_amount, reason="Rule R5",
            )
    else:
        if item_amount > 0:
            await _act(
                ctx, f"credit:{line['line_id']}", "payments_credit",
                order_id=order["id"], line_id=line["line_id"],
                amount=item_amount, customer=credit_customer, reason=reason_str,
            )
        if ship_amount > 0 and ship_line is not None:
            await _act(
                ctx, f"credit:{ship_line['line_id']}", "payments_credit",
                order_id=order["id"], line_id=ship_line["line_id"],
                amount=ship_amount, customer=credit_customer, reason="Rule R5",
            )

    action_word = "refund" if payout_type == "refund" else "store credit"
    label_note = "free return label" if is_shop_error else f"return label ({usd(p['return_label_fee_cents'])} label fee deducted)"
    return await _solve_with_reply(
        ctx, ticket_id,
        f"We have issued a {action_word} of {usd(total_amount)} and created your {label_note}.",
        rules_used,
        f"issued {action_word} of {usd(total_amount)} ({reason_str})",
    )
