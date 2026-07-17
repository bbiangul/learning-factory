# Field Operations Constraint Cards

These are artificial proof constraints for the operations benchmark.

Cite this document as `[Constraint Card]`.

## Downtown Cafe Saturday Launch

Project facts:

- Forecast demand: 180 covers.
- Service window: 7 hours.
- Barista station capacity: 34 drinks/hour.
- Kitchen hot line capacity: 42 entrees/hour.
- Maximum labor budget: 56 staff-hours.
- A runner must be assigned from noon-2pm.
- Allergy escalation owner: shift lead.

Design guidance:

- Protect the barista station during the first rush.
- Use one single source of truth board for prep, queue, and allergy status.
- Name green/yellow/red triggers.
- Include one labor tradeoff if demand exceeds plan.

## Retail Returns Desk Recovery

Project facts:

- Expected volume: 260 returns/day.
- Peak observed queue: 18 customers.
- Target wait: under 8 min.
- Triage categories: receipt, no receipt, damaged, online pickup.
- There are 3 registers.
- Only 2 registers can process damaged returns.
- One supervisor is available for exception approval.

Design guidance:

- Sort damaged returns before they reach the register.
- Keep online pickup returns out of the damaged-return lane.
- Escalate when queue age or queue length crosses yellow/red thresholds.

## Pick-Pack Surge

Project facts:

- Surge target: 1,200 orders.
- Wave duration: 6 hours.
- Pick rate: 55 lines/hour/person.
- Pack rate: 48 orders/hour/person.
- Error threshold: under 1.5%.
- Dock doors available: 2.

Design guidance:

- Check whether pick or pack is the bottleneck before assigning labor.
- Put quality check after pack, not before pick.
- Protect dock-door staging from overflow.
- Include a red trigger for error rate or dock congestion.

## Hotel Housekeeping Turnover

Project facts:

- Checkout rooms: 96.
- Turnover window: 5 hours.
- Standard room clean time: 28 min.
- Suite clean time: 45 min.
- Suites in the count: 18.
- Inspector coverage target: one inspector per 8 completed rooms/hour.
- Linen carts must be restocked every 90 min.

Design guidance:

- Separate suite teams from standard-room teams if possible.
- Use runner support for linen restock.
- Name the bottleneck if inspection lags cleaning.
- Include a red trigger for late room release.
