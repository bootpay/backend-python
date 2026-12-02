"""PG API - request_subscribe_automatic_transfer_billing_key wire-format tests (HTTP mock 기반)."""
from bootpay_backend.rest_client import BootpayBackend


class _Response:
    def json(self):
        return {'success': True}


def _client_with_capture(monkeypatch):
    captured = {}

    def fake_post(url, json=None, headers=None, params=None):
        captured['url'] = url
        captured['json'] = json
        return _Response()

    monkeypatch.setattr('requests.post', fake_post)
    return BootpayBackend(client_key='ck', secret_key='sk', mode='development'), captured


def _request(client, **kwargs):
    return client.request_subscribe_automatic_transfer_billing_key(
        pg='nicepay', order_name='정기결제', price=1000, subscription_id='sub_1',
        username='홍길동', bank_name='국민', bank_account='1234567890', identity_no='900101',
        phone='01000000000', **kwargs
    )


def test_cash_receipt_type_not_sent_by_default(monkeypatch):
    """지정하지 않으면 cash_receipt_type 이 None 으로 나가 현금영수증 자동 발행이 꺼진다."""
    client, captured = _client_with_capture(monkeypatch)
    _request(client)
    assert captured['url'] == 'https://dev-api.bootpay.co.kr/v2/request/subscribe/automatic-transfer'
    assert captured['json']['cash_receipt_type'] is None


def test_cash_receipt_type_sent_when_given(monkeypatch):
    client, captured = _client_with_capture(monkeypatch)
    _request(client, cash_receipt_type='지출증빙', cash_receipt_identity_no='1234567890')
    assert captured['json']['cash_receipt_type'] == '지출증빙'
    assert captured['json']['cash_receipt_identity_no'] == '1234567890'


def test_identity_fields_and_transfer_options(monkeypatch):
    client, captured = _client_with_capture(monkeypatch)
    _request(client, identity_type='personal', transfer_type='batch', automatic_transfer_user_id='u1')
    j = captured['json']
    assert j['identity_name'] == '홍길동'
    assert j['identity_type'] == 'personal'
    assert j['transfer_type'] == 'batch'
    assert j['automatic_transfer_user_id'] == 'u1'
    assert j['auth_type'] is None


def test_lookup_automatic_transfer_billing_key(monkeypatch):
    captured = {}

    def fake_get(url, json=None, headers=None, params=None):
        captured['url'] = url
        return _Response()

    monkeypatch.setattr('requests.get', fake_get)
    client = BootpayBackend(client_key='ck', secret_key='sk', mode='development')
    client.lookup_automatic_transfer_billing_key('rid')
    assert captured['url'] == 'https://dev-api.bootpay.co.kr/v2/request/subscribe/automatic-transfer/rid'
