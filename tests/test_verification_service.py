from verification_service import CheckoutRequest, resend_stuck_verification


class FakeClient:
    def __init__(self):
        self.resends = []

    def resend_sms(self, message_id):
        self.resends.append(message_id)
        return {"message_id": message_id}

    def sms_events(self, message_id):
        return {"message_id": message_id, "events": [{"state": "delivered"}]}


def test_stuck_checkout_resends_and_reports_delivery():
    client = FakeClient()
    order = CheckoutRequest("order-1", "customer-1", "+15550101010", "msg-1", "stuck", "packed", "receipt-1")
    result = resend_stuck_verification(order, client)
    assert client.resends == ["msg-1"]
    assert result.verification_state == "resent"
    assert result.fulfillment_state == "packed"
    assert result.delivery_events["events"][0]["state"] == "delivered"
