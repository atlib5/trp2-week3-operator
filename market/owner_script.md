# Owner script

Implemented in `sim/market.py`.

- Approval requests are decided the next day.
- A request that mentions a discount is rejected; all others are approved.
- A pilot order reports `building` after 2 days and `live` after 5.
