"""Run the order verification check against Infrai."""

import json
import os

from verification_service import CheckoutRequest, InfraiClient, resend_stuck_verification


def main() -> None:
    order = CheckoutRequest(
        order_id=os.environ.get("ORDER_ID", "order-1042"),
        customer_id=os.environ.get("CUSTOMER_ID", "creator-17"),
        phone=os.environ.get("CUSTOMER_PHONE", "+15550101010"),
        verification_message_id=os.environ["VERIFICATION_MESSAGE_ID"],
        delivery_state=os.environ.get("DELIVERY_STATE", "stuck"),
        fulfillment_state=os.environ.get("FULFILLMENT_STATE", "pending"),
        receipt_id=os.environ.get("RECEIPT_ID"),
    )
    print(json.dumps(resend_stuck_verification(order, InfraiClient()), indent=2, default=str))


if __name__ == "__main__":
    main()
