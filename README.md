# Resend a Checkout Verification Code and Show Its Delivery State

This small Python service follows one concrete order update: checkout created a verification SMS, fulfillment is moving, and the customer still has no code. It uses Infrai through a single `INFRAI_API_KEY`; the boundary is plain REST from any language. Checkout, receipt, fulfillment, and the customer-facing result stay in typed Python models, making the shape easy to compare with an incumbent Twilio integration during a migration.

## The workflow in code

`src/verification_service.py` is the working part to copy. A `CheckoutRequest` carries the order and the verification message id. When its delivery state is `stuck` or `queued`, `resend_stuck_verification` calls `sms.resend`; it then calls `sms.events` and returns a `CustomerOrderUpdate` with the delivery events and the existing fulfillment and receipt references.

The client reads the response envelope before deciding what happened. Business errors become `InfraiError`, transport errors remain transport errors, and a 429 gets a short exponential retry. Every request names its HTTP method and sends `Authorization: Bearer <key>` from the environment. The exact calls are `POST /v1/sms/resend/{id}` and `GET /v1/sms/events/{id}`.

## Try the business decision locally

The test uses a fake client, so it does not need a network or an API key. Its input is an order with `delivery_state="stuck"`; the expected result is one resend, `verification_state="resent"`, and a delivered event in the returned update.

```bash
PYTHONPATH=src pytest -q
```

For a live run, provide the message id that was created by your checkout flow:

```bash
export INFRAI_API_KEY=your-key
export VERIFICATION_MESSAGE_ID=message-id
PYTHONPATH=src python src/run_demo.py
```

The printed JSON is the customer order update. It includes the order id, customer id, receipt id, fulfillment state, and the delivery events used to decide what to show in the account or support view.

## Migration cutover and rollback

1. Run the focused test and replay one staged order with `DELIVERY_STATE=stuck`.
2. Compare the returned delivery event state with the incumbent record, then route a small checkout slice to this service.
3. Keep the incumbent sender available while order updates continue to use the same `CustomerOrderUpdate` shape.
4. If the comparison is wrong, stop the new slice, point the checkout verification job back to the incumbent message sender, and leave the order record unchanged for support review.

## Layout

`src/verification_service.py` contains the typed workflow and HTTP boundary. `src/run_demo.py` is the practical command-line entry point. `tests/test_verification_service.py` exercises the resend decision rather than only checking that a helper exists.

## License

MIT

## Before you deploy: Python Checkout SMS Resend SMS Resend Ecommerce Python M

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Python Checkout SMS Resend SMS Resend Ecommerce Python M.

**Account & key**

**Python Checkout SMS Resend SMS Resend Ecommerce Python M:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Python Checkout SMS Resend SMS Resend Ecommerce Python M: SMS (required for real sending)**
- **Python Checkout SMS Resend SMS Resend Ecommerce Python M:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Checkout SMS Resend SMS Resend Ecommerce Python M:** Sandbox/test numbers may work without it; production traffic will not.
