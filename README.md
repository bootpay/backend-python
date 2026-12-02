
## Bootpay Python Server Side Library
부트페이 공식 파이썬 라이브러리 입니다 (서버사이드 용)

Python 언어로 작성된 어플리케이션, 프레임워크 등에서 사용가능합니다.

* PG 결제창 연동은 클라이언트 라이브러리에서 수행됩니다. (Javascript, Android, iOS, React Native, Flutter 등)
* 결제 검증 및 취소, 빌링키 발급, 본인인증 등의 수행은 서버사이드에서 진행됩니다. (Java, PHP, Python, Ruby, Node.js, Go, ASP.NET 등)

## 목차 
- [사용하기](#사용하기)
   - [1. 토큰 발급](#1-토큰-발급)
   - [2. 결제 단건 조회](#2-결제-단건-조회)
   - [3. 결제 취소 (전액 취소 / 부분 취소)](#3-결제-취소-전액-취소--부분-취소)
   - [4. 자동/빌링/정기 결제](#4-자동빌링정기-결제)
      - [4-1. 카드 빌링키 발급](#4-1-카드-빌링키-발급)
      - [4-2. 계좌 빌링키 발급](#4-2-계좌-빌링키-발급)
      - [4-3. 결제 요청하기](#4-3-결제-요청하기)
      - [4-4. 결제 예약하기](#4-4-결제-예약하기)
      - [4-5. 예약 조회하기](#4-5-예약-조회하기)
      - [4-6. 예약 취소하기](#4-6-예약-취소하기)
      - [4-7. 빌링키 삭제하기](#4-7-빌링키-삭제하기)
      - [4-8. 빌링키 조회하기](#4-8-빌링키-조회하기)
   - [5. 회원 토큰 발급요청](#5-회원-토큰-발급요청)
   - [6. 서버 승인 요청](#6-서버-승인-요청)
   - [7. 본인 인증 결과 조회](#7-본인-인증-결과-조회)
   - [8. 에스크로 이용시 PG사로 배송정보 보내기](#8-에스크로-이용시-pg사로-배송정보-보내기)
   - [9-1. 현금영수증 발행하기](#9-1-현금영수증-발행하기)
   - [9-2. 현금영수증 발행 취소](#9-2-현금영수증-발행-취소)
   - [9-3. 별건 현금영수증 발행](#9-3-별건-현금영수증-발행)
   - [9-4. 별건 현금영수증 발행 취소](#9-4-별건-현금영수증-발행-취소)
   - [10. 뱅크알람 입금대기](#10-뱅크알람-입금대기-무통장-입금-자동-확인)
   - [11. 입점사 지급 요청](#11-입점사-지급-요청)
   - [12. 마켓플레이스(리셀러) API](#12-마켓플레이스리셀러-api)
- [Example 프로젝트](#example-프로젝트)
- [Documentation](#documentation)
- [기술문의](#기술문의)
- [License](#license)


## pypi로 설치하기
```
pip install bootpay-backend
```


## 환경변수 설정

예제와 테스트는 각 SDK 루트의 `.env` 파일을 우선 읽습니다. 먼저 `.env.example`을 복사한 뒤 필요한 키만 변경하세요. `.env`는 gitignore 처리되어 커밋되지 않습니다.

```bash
cp .env.example .env
# BOOTPAY_ENV=production 또는 development
```

주요 변수:

```env
BOOTPAY_ENV=production
BOOTPAY_PG_CLIENT_KEY_PROD=...
BOOTPAY_PG_SECRET_KEY_PROD=...
BOOTPAY_PG_CLIENT_KEY_DEV=...
BOOTPAY_PG_SECRET_KEY_DEV=...
BOOTPAY_COMMERCE_CLIENT_KEY_PROD=...
BOOTPAY_COMMERCE_SECRET_KEY_PROD=...
BOOTPAY_COMMERCE_CLIENT_KEY_DEV=...
BOOTPAY_COMMERCE_SECRET_KEY_DEV=...
```

변수가 없으면 SDK 테스트용 기본값(NodeJS 기준 ck/sk)으로 fallback 합니다.

# 사용하기

> 권장 인증 방식은 `client_key/secret_key`입니다. 기존 positional `application_id/private_key` 방식도 계속 지원됩니다.

```python

import os
from bootpay_backend import BootpayBackend

bootpay = BootpayBackend(client_key=os.getenv('BOOTPAY_PG_CLIENT_KEY_PROD'), secret_key=os.getenv('BOOTPAY_PG_SECRET_KEY_PROD'))

token = bootpay.get_access_token() 
if 'error_code' not in token:
    # 토큰 발급 성공 
    print(token)
```


## 1. 토큰 발급

부트페이와 서버간 통신을 하기 위해서는 부트페이 서버로부터 토큰을 발급받아야 합니다.  
발급된 토큰은 30분간 유효하며, 최초 발급일로부터 30분이 지날 경우 토큰 발급 함수를 재호출 해주셔야 합니다.

```python
bootpay = BootpayBackend(client_key=os.getenv('BOOTPAY_PG_CLIENT_KEY_PROD'), secret_key=os.getenv('BOOTPAY_PG_SECRET_KEY_PROD'))

token = bootpay.get_access_token() 
if 'error_code' not in token:
    # 토큰 발급 성공 
    print(token)
```


## 2. 결제 단건 조회
결제창 및 정기결제에서 승인/취소된 결제건에 대하여 올바른 결제건인지 서버간 통신으로 결제검증을 합니다.
```python 
response = bootpay.receipt_payment('62b2c3c2d01c7e001bc20b10')
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```

## 3. 결제 취소 (전액 취소 / 부분 취소)
price를 지정하지 않으면 전액취소 됩니다. 
* 휴대폰 결제의 경우 이월될 경우 이통사 정책상 취소되지 않습니다
* 정산받으실 금액보다 취소금액이 클 경우 PG사 정책상 취소되지 않을 수 있습니다. 이때 PG사에 문의하시면 되겠습니다.
* 가상계좌의 경우 CMS 특약이 되어있지 않으면 취소되지 않습니다. 그러므로 결제 테스트시에는 가상계좌로 테스트 하지 않길 추천합니다. 

부분취는 카드로 결제된 건만 가능하며, 일부 PG사만 지원합니다. 요청시 price에 금액을 지정하시면 되겠습니다. 
* (지원가능 PG사: 이니시스, kcp, 다날, 페이레터, 나이스페이, 카카오페이, 페이코)

간혹 개발사에서 실수로 여러번 부분취소를 보내서 여러번 취소되는 경우가 있기때문에, 부트페이에서는 부분취소 중복 요청을 막기 위해 cancel_id 라는 필드를 추가했습니다. cancel_id를 지정하시면, 해당 건에 대해 중복 요청방지가 가능합니다.  
```python 
response = bootpay.cancel_payment(
        receipt_id='62ba5a3cd01c7e001fb45c46', 
        cancel_id=str(uuid.uuid4()),
        cancel_username='test', 
        cancel_message='test결제 취소'
    )
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```

## 4. 자동/빌링/정기 결제

## 4-1. 카드 빌링키 발급
REST API 방식으로 고객으로부터 카드 정보를 전달하여, PG사에게 빌링키를 발급받을 수 있습니다. 
발급받은 빌링키를 저장하고 있다가, 원하는 시점, 원하는 금액에 결제 승인 요청하여 좀 더 자유로운 결제시나리오에 적용이 가능합니다.
* 비인증 정기결제(REST API) 방식을 지원하는 PG사만 사용 가능합니다. 
```python 
response = bootpay.request_subscribe_billing_key(
        pg='나이스페이',
        order_name='테스트결제',
        subscription_id=str(time.time()),
        card_no="5570********1074", # 카드번호 
        card_pw="**", # 카드 비밀번호 2자리 
        card_identity_no="******", # 카드 소주 생년월일 
        card_expire_year="**", # 카드 유효기간 년 2자리 
        card_expire_month="**",  # 카드 유효기간 월 2자리 

    )
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```


## 4-2. 계좌 빌링키 발급
REST API 방식으로 고객의 계좌 정보를 전달하여, PG사에게 빌링키 발급을 요청합니다. 요청 후 빌링키가 바로 발급되진 않고, 출금동의 확인 절차까지 진행해야 빌링키가 발급됩니다.
먼저 빌링키를 요청합니다.
```python 
response = bootpay.request_subscribe_automatic_transfer_billing_key(
        pg="나이스페이",
        order_name='테스트결제',
        subscription_id=str(time.time()),
        price=1000,
        username='홍길동',
        bank_name='국민',
        bank_account='67560123412342472',
        identity_no='901014',
        cash_receipt_identity_no='01012341234',
        phone='01012341234'
    )
```

이후 빌링키 발급 요청시 응답받은 receipt_id로, 출금 동의 확인을 요청합니다.
```python
response = bootpay.publish_automatic_transfer_billing_key(
    receipt_id="66542d4be86c1eedf6b17965",
)
```


## 4-3. 결제 요청하기
발급된 빌링키로 원하는 시점에 원하는 금액으로 결제 승인 요청을 할 수 있습니다. 잔액이 부족하거나 도난 카드 등의 특별한 건이 아니면 PG사에서 결제를 바로 승인합니다.

```python 
response = bootpay.request_subscribe_card_payment(
        billing_key='62b2c3cfd01c7e001cc20a84',
        order_name='테스트결제',
        order_id=str(time.time()),
        price=100,
        user={
            "phone": '01000000000',
            "username": '홍길동',
            "email": 'test@bootpay.co.kr'
        }
    )
if 'error_code' not in response:
    # 요청 성공 
    print(response)
``` 
## 4-4. 결제 예약하기
원하는 시점에 4-1로 결제 승인 요청을 보내도 되지만, 빌링키 발급 이후에 바로 결제 예약 할 수 있습니다. (빌링키당 최대 10건)
```python 
response = bootpay.subscribe_payment_reserve(
        billing_key='[ 빌링키 ]',
        order_name='테스트결제',
        order_id=str(time.time()),
        price=1000,
        user={
            "phone": '01000000000',
            "username": '홍길동',
            "email": 'test@bootpay.co.kr'
        },
        reserve_execute_at=(datetime.datetime.now() + datetime.timedelta(seconds=5)).astimezone().strftime(
            '%Y-%m-%dT%H:%M:%S%z')
    )
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```

## 4-5. 예약 조회하기
예약시 응답받은 reserveId로 예약된 건을 조회합니다.
```python
response = bootpay.subscribe_payment_reserve_lookup('6490149ca575b40024f0b70d')
print(response)
```

## 4-6. 예약 취소하기
예약시 응답받은 reserveId로 예약된 건을 취소합니다.
```python
result = bootpay.cancel_subscribe_reserve(
        '612debc70d681b0039e6133d'
    )
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```

## 4-7. 빌링키 삭제하기
발급된 빌링키를 삭제합니다. 삭제하더라도 예약된 결제건은 취소되지 않습니다. 예약된 결제건 취소를 원하시면 예약 취소하기를 요청하셔야 합니다. 
```python 
response = bootpay.destroy_billing_key(
        billing_key='62b2c3cfd01c7e001cc20a85',
)
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```

## 4-8. 빌링키 조회하기
클라이언트에서 빌링키 발급시, 보안상 클라이언트 이벤트에 빌링키를 전달해주지 않습니다. 그러므로 이 API를 통해 조회해야 합니다.
다음은 빌링키 발급 요청했던 receiptId 로 빌링키를 조회합니다.
```python 
response = bootpay.lookup_subscribe_billing_key('62b2c3c2d01c7e001bc20b10')
if 'error_code' not in response:
    # 요청 성공 
    print(response)
```
아래는 billingKey로 조회합니다.
```python 
response = bootpay.lookup_billing_key('66542dfb4d18d5fc7b43e1b6')
print(response)
```

## 5. 회원 토큰 발급요청
ㅇㅇ페이 사용을 위해 가맹점 회원의 토큰을 발급합니다. 가맹점은 회원의 고유번호를 관리해야합니다.
이 토큰값을 기반으로 클라이언트에서 결제요청(payload.user_token) 하시면 되겠습니다.
```python 
result = bootpay.request_user_token({
        'user_id': '12341-234',
        'email': 'test@email.com',
        'name': '홍길동',
        'gender': '1',
        'birth': '901014',
        'phone': '01012341234'
    })
if 'error_code' not in token: 
    # 요청 성공 
    print(response)
``` 

## 6. 서버 승인 요청 
결제승인 방식은 클라이언트 승인 방식과, 서버 승인 방식으로 총 2가지가 있습니다.

클라이언트 승인 방식은 pythonscript나 native 등에서 confirm 함수에서 진행하는 일반적인 방법입니다만, 경우에 따라 서버 승인 방식이 필요할 수 있습니다.

필요한 이유 
1. 100% 안정적인 결제 후 고객 안내를 위해 - 클라이언트에서 PG결제 진행 후 승인 완료될 때 onDone이 수행되지 않아 (인터넷 환경 등), 결제 이후 고객에게 안내하지 못할 수 있습니다  
2. 단일 트랜잭션의 개념이 필요할 경우 - 재고파악이 중요한 커머스를 운영할 경우 트랜잭션 개념이 필요할 수 있겠으며, 이를 위해서는 서버 승인을 사용해야 합니다. 

```python 
result = bootpay.confirm_payment(
    receipt_id='612df0250d681b001de61de6'
)
if 'error_code' not in token: 
    # 요청 성공 
    print(response)
```

## 7. 본인 인증 결과 조회 
다날 본인인증 후 결과값을 조회합니다. 
다날 본인인증에서 통신사, 외국인여부, 전화번호 이 3가지 정보는 다날에 추가로 요청하셔야 받으실 수 있습니다.
```python 
result = bootpay.certificate(
        receipt_id='612df0250d681b001de61de6'
)
if 'error_code' not in token: 
    # 요청 성공 
    print(response)
```


8. (에스크로 이용시) PG사로 배송정보 보내기
현금 거래에 한해 구매자의 안전거래를 보장하는 방법으로, 판매자와 구매자의 온라인 전자상거래가 원활하게 이루어질 수 있도록 중계해주는 매매보호서비스입니다. 국내법에 따라 전자상거래에서 반드시 적용이 되어 있어야합니다. PG에서도 에스크로 결제를 지원하며, 에스크로 결제 사용을 원하시면 PG사 가맹시에 에스크로결제를 미리 얘기하고나서 진행을 하시는 것이 수월합니다.

PG사로 배송정보( 이니시스, KCP만 지원 )를 보내서 에스크로 상태를 변경하는 API 입니다.
```python 
response = bootpay.shipping_start(
        receipt_id="62a946aad01c7e001b7dc20b",
        tracking_number='3989838',
        delivery_corp='CJ대한통운',
        user={
            "phone": '01000000000',
            "username": '홍길동',
            "address": "서울특별시 종로구",
            "zipcode": "039899"
        }
)
if 'error_code' not in token: 
    # 요청 성공 
    print(response)
```

## 9-1. 현금영수증 발행하기 
bootpay api를 통해 결제된 건에 대하여 현금영수증을 발행합니다. 

```python 
response = bootpay.cash_receipt_publish_on_receipt(
        receipt_id='62e0f11f1fc192036b1b3c92',
        username='테스트',
        email='test@bootpay.co.kr',
        phone='01000000000',
        identity_no='01000000000',
        cash_receipt_type='소득공제'
    )
if 'error_code' not in token:
   # 요청 성공
   print(response)
```


## 9-2. 현금영수증 발행 취소 
9-1을 통해 발행한 현금영수증을 취소합니다. 
```python 
response = bootpay.cash_receipt_cancel_on_receipt(
        receipt_id='62e0f11f1fc192036b1b3c92',
    )
if 'error_code' not in token:
   # 요청 성공
   print(response)
```

## 9-3. (별건) 현금영수증 발행
부트페이 결제와 상관없이 금액, 상품명, 현금영수증 발행정보 등을 보내 현금영수증을 발행하는 API 입니다 

`pg` 는 선택 파라미터입니다. 생략하면 프로젝트에 설정된 기본 PG 로 발행됩니다.
```python 
 response = bootpay.request_cash_receipt(
        pg='토스',  # 생략 가능 (미지정 시 기본 PG 사용)
        price=1000,
        order_name='테스트',
        cash_receipt_type='소득공제',
        user={
            "username": '부트페이',
            "phone": '01000000000',
            "email": "bootpay@bootpay.co.kr"
        },
        identity_no='01000000000',
        purchased_at=datetime.datetime.now().astimezone().strftime(
            '%Y-%m-%dT%H:%M:%S%z'),
        order_id=str(time.time())
    )
if 'error_code' not in token:
   # 요청 성공
   print(response)
```

## 9-4. (별건) 현금영수증 발행 취소 
9-3을 통해 발행한 현금영수증을 취소합니다.
```python 
response = bootpay.cancel_cash_receipt(
        receipt_id='62f20fc21fc192036b4f6f89',
        cancel_username='시스템',
        cancel_message='테스트'
    )
if 'error_code' not in token:
   # 요청 성공
   print(response)
```

## 10. 뱅크알람 입금대기 (무통장 입금 자동 확인)

가맹점 서버가 아직 입금되지 않은 주문을 등록하면, 판매자 폰의 입금 알림 중 **금액 · 입금자명**이 맞는 것을
뱅크알람이 그 주문에 연결해 입금을 확인하고 입금 웹훅으로 알립니다.
전부 supervisor 전용이며, 인스턴스 role 과 무관하게 `BOOTPAY-ROLE: supervisor` 로 나갑니다.

```python
import os

from bootpay_backend.commerce import BootpayCommerce

commerce = BootpayCommerce(
    client_key=os.getenv('BOOTPAY_COMMERCE_CLIENT_KEY_PROD'),
    secret_key=os.getenv('BOOTPAY_COMMERCE_SECRET_KEY_PROD')
)
commerce.get_access_token()

# 판매자 입금 계좌 목록 — 첫 계좌가 대표 계좌(primary: true)
accounts = commerce.deposit.accounts()['accounts']

# 웹훅 서명 비밀값 발급 — ⚠️ 원문은 이 응답에서만 받습니다. 다시 부르면 바뀝니다
secret = commerce.deposit.webhook_secret()['secret']

# 입금대기 등록 — 같은 merchant_order_id 로 같은 금액·입금자명·계좌를 다시 보내면 기존 주문을 돌려줍니다
# (하나라도 다르면 18110 BANK_DEPOSIT_MERCHANT_ID_CONFLICT)
commerce.deposit.create({
    'merchant_order_id': 'ORDER_1234',
    'price': 15000,
    'depositor': '홍길동',               # 은행 입금 알림과 맞춰 볼 이름
    'order_name': '티셔츠 외 1건',       # 미지정시 '무통장 입금'
    'memo': '관리자 메모',
    'buyer_name': '홍길동',              # 미지정시 입금자명
    'buyer_email': 'buyer@example.com',  # 주면 입금 안내 · 확인 메일 (무료)
    'account_id': accounts[0]['id'],      # 미지정시 대표 계좌
    'webhook_url': 'https://example.com/hooks/deposit',  # 비밀값을 먼저 발급받아야 합니다(18131)
    # 구매자 알림톡 (유료) — buyer_phone 필수, link 는 https
    # 'notify': {'deposit_guide': True, 'deposit_paid': True, 'link': 'https://example.com/orders/ORDER_1234'},
})

# 조회 · 취소 — 가맹점 주문번호 또는 부트페이 주문번호
commerce.deposit.detail('ORDER_1234')  # status: awaiting · paid · expired · cancelled
commerce.deposit.cancel('ORDER_1234')  # 이미 닫힌 주문은 그대로 돌려줍니다
```

`webhook_secret(idempotency_key=None)` · `cancel(id, idempotency_key=None)` 은 멱등 키 선택 인자를 받고,
`create(params)` 는 `params['idempotency_key']` 로 받습니다. 미지정시 호출할 때마다 새 UUID 를 사용합니다.

> 입금 웹훅은 `X-Bootpay-Signature: sha256=HMAC_SHA256(secret, "{X-Bootpay-Timestamp}.{raw_body}")` 로 서명됩니다.
> 이벤트 코드는 `BANK_DEPOSIT_WEBHOOK_EVENT_*` 상수(400~407)를 참고하세요.

## 11. 입점사 지급 요청

가맹점 지정 금액(`manual`) 정산 방식에서 입점사와 지급액을 정해 지급 원장에 등록합니다.
실제 송금은 별도 배치가 처리하며, 세 API 모두 인스턴스 role과 무관하게 `BOOTPAY-ROLE: supervisor`로 나갑니다.

```python
from bootpay_backend.commerce import BootpayCommerce

commerce = BootpayCommerce(client_key='CLIENT_KEY', secret_key='SECRET_KEY')

# 등록 — 같은 merchant_payout_id 재호출은 처음 생성한 항목을 돌려줍니다
commerce.payout.create({
    'sub_seller_id': 'SUB_SELLER_ID',
    'amount': 150000,
    'merchant_payout_id': 'PAYOUT_20261112_001',
    'order_number': 'ORDER_1234',       # 선택
    'payout_date': '2026-11-20',        # 선택, YYYY-MM-DD
})

# merchant_payout_id 또는 지급 항목 id로 조회
commerce.payout.detail('PAYOUT_20261112_001')

# 목록은 전체 개수 래퍼 없는 지급 항목 배열입니다
commerce.payout.list({
    'status': 'ready', 'sub_seller_id': 'SUB_SELLER_ID',
    'from': '2026-11-01', 'to': '2026-11-30', 'page': 1, 'limit': 20,
})
```

`status`는 `ready` · `held` · `sending` · `requested` · `processing` · `succeeded` · `failed` ·
`cancelled` · `unknown` · `void` 중 하나입니다. 세 메서드 모두 명시적 `idempotency_key`를 받을 수 있고,
미지정하면 호출마다 새 UUID를 사용합니다.

## 12. 마켓플레이스(리셀러) API

리셀러가 하위 가맹점 · 프로젝트 · 결제수단 · 키 · 온보딩을 관리하는 API(`/v2/reseller/...`)입니다. PG 클라이언트(`BootpayBackend`)에 붙어 있고,
**리셀러 본인의 `client_key` / `secret_key`** 로 부릅니다(매 요청 Basic Auth). 하위 셀러 프로젝트의 키가 아닙니다.

- 요청 본문은 넘긴 인자만 보냅니다. 넘기지 않은 인자는 빠지고 `None` 은 `null` 로 갑니다 — `update_seller` 에서 `None` 은 그 값을 비웁니다.
- `update_reseller_webhook` 은 보낸 값으로 설정 전체를 바꿉니다. 비밀만 교체할 때도 현재 `url` · `events` 를 같이 보내세요.
- 반환은 다른 PG 메서드처럼 응답 dict 이고, 실패는 `{'error_code', 'message'}` dict 입니다.
- 쿼리는 `None` · 빈 문자열 · 빈 list 인 값을 뺍니다.
- 경로 id 와 필수값(`provider_id` · `app_id` · `target`)이 비어 있거나 공백뿐이면 요청 없이 `ValueError` 가 납니다. 웹훅 `url` 의 빈 문자열은 「끄기」라 그대로 보냅니다.

| 묶음 | 메서드 |
|---|---|
| 가맹점 | `create_seller` · `list_sellers` · `lookup_seller` · `update_seller` · `lookup_reseller_me` · `test_destroy_provider`(개발 환경 전용) |
| 프로젝트 | `list_seller_apps` · `lookup_seller_app` · `create_seller_app` · `retry_seller_app_commerce` · `member_invite` |
| 결제 | `list_pgs` · `list_seller_app_payment_methods` · `update_seller_payment_resources` · `update_seller_app_payment_lock` |
| 키 | `list_seller_app_key_chains` · `create_seller_app_key_chain` · `revoke_seller_app_key_chain` · `reissue_seller_app_keys` · `list_key_chain_scopes` |
| 온보딩 | `create_onboarding_session` · `list_seller_onboardings` · `submit_seller_onboarding` · `update_seller_onboarding` · `create_seller_file_grant` · `list_agreements` · `list_onboarding_documents` · `download_onboarding_document` |
| 웹훅 | `lookup_reseller_webhook` · `update_reseller_webhook` · `lookup_commerce_webhook` · `update_commerce_webhook` |
| 알림톡 · 이용료 | `link_alimtalk_channel` · `lookup_reseller_billing` |

```python
import os
from bootpay_backend import BootpayBackend

bootpay = BootpayBackend(client_key=os.environ['BOOTPAY_RESELLER_CLIENT_KEY'],
                         secret_key=os.environ['BOOTPAY_RESELLER_SECRET_KEY'])

# 하위 가맹점 + 기본 프로젝트 + 첫 결제수단 — 응답의 private_key · resource 원문은 로그에 남기지 마세요
seller = bootpay.create_seller(
    primary_key='shop_1024', company_name='부트상점', email='owner@example.com',
    project={'name': '부트상점', 'real': '실물'},
    resources=[{'pg': 'nicepay', 'method': 'card', 'sandbox': True}],
)

# 결제수단 갱신 (PATCH) — 같은 pg+method 의 resource 는 통째로 덮어씁니다
bootpay.update_seller_payment_resources(seller['apps'][0]['app_id'], [
    {'pg': 'nicepay', 'method': 'card', 'resource': {'mid': 'MID', 'mkey': 'MKEY'}},
])

# PG 신청서 접수 — idempotency_key 는 Idempotency-Key 헤더, 나머지 키워드는 신청서 칸
onboarding = bootpay.submit_seller_onboarding(
    seller['provider_id'], 'nicepay',
    [{'code': 'pg_terms', 'version': 3, 'agreed_at': '2026-12-01T10:00:00+09:00', 'ip': '203.0.113.10'}],
    idempotency_key='onboarding-shop_1024',
    company_name='부트상점', seller_type=3, regist_no='1234567890',  # ... 신청서 칸
)

# 사업자등록증 원문 — {'data': bytes, 'content_type', 'filename'}
file = bootpay.download_onboarding_document(seller['provider_id'], onboarding['onboarding_id'], 'business_license')
```

## Example 프로젝트

[적용한 샘플 프로젝트](https://github.com/bootpay/backend-python-example)을 참조해주세요

## Documentation

- [부트페이 결제 개발문서](https://developers.bootpay.ai)
- [부트페이 커머스 개발문서](https://commerce.bootpay.ai)

## 기술문의

[부트페이 홈페이지](https://www.bootpay.ai)에서 문의해주세요!

## License

[MIT License](https://opensource.org/licenses/MIT).

