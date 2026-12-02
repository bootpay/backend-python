### Unreleased

#### 마켓플레이스(리셀러) API 34종 추가

* PG 클라이언트(`BootpayBackend`)에 `/v2/reseller/...` 메서드 34개를 붙였다(`bootpay_backend/reseller.py` 의 `BootpayResellerMixin`) — 가맹점(`create_seller` · `list_sellers` · `lookup_seller` · `update_seller` · `lookup_reseller_me` · `test_destroy_provider`),
  프로젝트(`list_seller_apps` · `lookup_seller_app` · `create_seller_app` · `retry_seller_app_commerce` · `member_invite`), 결제(`list_pgs` · `list_seller_app_payment_methods` · `update_seller_payment_resources` · `update_seller_app_payment_lock`),
  키(`list_seller_app_key_chains` · `create_seller_app_key_chain` · `revoke_seller_app_key_chain` · `reissue_seller_app_keys` · `list_key_chain_scopes`),
  온보딩(`create_onboarding_session` · `list_seller_onboardings` · `submit_seller_onboarding` · `update_seller_onboarding` · `create_seller_file_grant` · `list_agreements` · `list_onboarding_documents` · `download_onboarding_document`),
  웹훅(`lookup_reseller_webhook` · `update_reseller_webhook` · `lookup_commerce_webhook` · `update_commerce_webhook`), `link_alimtalk_channel` · `lookup_reseller_billing`.
* 리셀러 본인의 `client_key` / `secret_key` 로 부른다(매 요청 Basic Auth).
* 본문은 넘긴 인자만 보낸다 — 넘기지 않은 인자는 빠지고 `None` 은 `null` 로 간다. GET · DELETE 는 본문 없이 쿼리로, `None` · 빈 문자열 · 빈 list 인 쿼리는 뺀다.
* `update_seller_payment_resources` 는 `PATCH`. `submit_seller_onboarding(..., idempotency_key=)` 는 `Idempotency-Key` 헤더.
* `download_onboarding_document` 는 `{'data': bytes, 'content_type', 'filename'}` 을 돌려준다. 실패는 다른 메서드처럼 오류 dict — 2xx 라도 응답이 JSON 이면 오류로 보고, `error_code` 가 없으면 `-100` 을 채운다.
  `filename` 은 `filename*`(RFC 5987 `charset'lang'value`)을 먼저 읽고, 없으면 `filename` 을 읽는다.
* `test_destroy_provider` 는 성공 시 빈 본문 200 을 `{}` 로 돌려준다.
* 경로 id 는 URL 인코딩하고, 비어 있거나 공백뿐이면 요청을 보내지 않고 `ValueError` 를 던진다(빈 id 가 목록 경로로 라우팅되는 것을 막는다).
* 필수값(`list_seller_apps` 의 `provider_id`, `revoke_seller_app_key_chain` · `reissue_seller_app_keys` 의 `app_id` · `target`, `list_key_chain_scopes` 의 `target`)이 `None` · 빈(공백뿐인) 문자열이면 요청 없이 `ValueError`. 웹훅 `url` 은 `None` 만 막고 빈 문자열은 「끄기」로 보낸다.
* 요청기: 리셀러 전용 `_reseller_request` 를 추가했다(PATCH · 쿼리 · 추가 헤더 · 바이너리 · 빈 본문). 기존 메서드의 요청 경로는 바뀌지 않았다.
* 테스트: `tests/pg/test_reseller_wire_format.py` (requests mock, 네트워크 없음).

### 2.12.0

#### 동작 변경 — 자동이체 빌링키 발급의 현금영수증 기본값 제거

* `request_subscribe_automatic_transfer_billing_key(cash_receipt_type=...)` 기본값을 `'소득공제'` 에서 `None` 으로 바꿨다.
  서버는 빌링키에 `cash_receipt_type` 이 있으면 그 빌링키로 결제할 때마다 현금영수증을 자동 발행하므로(발행 번호가 없으면 `phone`),
  지정하지 않아도 매 결제 현금영수증이 나갔다. 이제 지정할 때만 발행된다 — 계속 발행하려면 `cash_receipt_type='소득공제'` 를 명시한다.

#### 동작 변경 — 청구서 발송 타입 상수 값 정정

* 서버(1 알림톡 · 2 문자 · 3 이메일 · 4 웹훅)와 값이 뒤바뀌어 있었다. `INVOICE_SEND_TYPE_KAKAO` 2 → 1, `INVOICE_SEND_TYPE_SMS` 1 → 2.
  이 상수로 `send_types` 를 만들던 코드는 이제 이름대로 발송된다(전에는 SMS 상수가 알림톡, KAKAO 상수가 문자로 나갔다).
* `INVOICE_SEND_TYPE_PUSH`(4) 는 남기되 deprecated — 청구서 발송에 쓰이지 않는다(서버가 무시한다).

#### 커머스 타입 힌트를 서버에 맞춤 (런타임 동작 변경 없음)

* `CommerceProduct.desc`, `CommerceInvoice` 에 `products`(`CommerceInvoiceProduct`) · `use_notification` · `invoice_url`,
  `RequestCancelParameter` 에 `cancel_id` · `cancel_price` · `cancel_tax_free_price` · `cancel_message` · `cancel_requester` 추가.
* `ProductStatusParams` 에 재고 필드 `use_stock` · `stock` · `use_stock_safe` · `stock_safe` · `use_option_stock` 추가 — 서버 `PUT /v1/products/:id/status` 가 읽는다.
  「재고는 update 로」 안내를 정정했다. ⚠️ stock · stock_safe 를 보내지 않으면 서버가 0 으로 저장한다(서버 수정 전) — 상태만 바꿀 때도 현재 재고를 함께 보낸다.
* 주문 · 구독 `status` 를 `Union[int, str]` 로 — 응답은 `'payment_completed'` 같은 enum 문자열로 온다. 목록 필터도 둘 다 받는다.

#### docstring 정정

* `BootpayBackend` · `BootpayCommerceResource`: API 오류는 예외가 아니라 `{'error_code', 'message'}` dict 로 돌아온다고 명시.
* 커머스 목록 메서드 반환을 서버 응답대로 `{'list', 'count'}` 로 정정(`{'items', 'total'}` 아님). `order_cancel.list` 는 주문을 못 찾으면 오류다.
* `invoice.notify` 의 `send_types` 번호를 서버 기준(1 알림톡 · 2 문자 · 3 이메일)으로 정정.
* `product.products` 의 「keyword 를 서버가 읽지 않는다」 안내 정정 — 서버가 읽는다.

### 2.11.0

#### 엔드포인트별 BOOTPAY-ROLE 고정 (user·supervisor·manager)

* 서버는 `"<role>:<scope>"` 를 정확히 검사해, role 헤더가 없는 메서드는 인스턴스 role(`as_manager()` 등)이 맞지 않으면 401 `API_ROLE_NOT_SUPPORT(-50)` 로 실패했다.
  이제 커머스 메서드가 인스턴스 role 에 기대지 않고 엔드포인트별 role 을 고정해 보낸다(인스턴스 role API 는 그대로).
* `user` 고정: cart·category 조회·order 조회·point·product 조회(`list`/`products`/`detail`/`product_detail`)·store·user 전체·user_group 생성/조회/수정·coupon `download`·order_subscription 목록/상세.
* `supervisor` 고정: `order_subscription_bill.update`·`webhook.send_test`.
* `user_or_supervisor`(인스턴스 role 이 supervisor 면 supervisor, 그 외 manager 포함은 user): coupon `list`/`available`, order_cancel `request`, order_subscription_bill `detail`. (order_subscription `update` 는 supervisor 고정)
* 이미 role 을 명시하던 엔드포인트는 기존 동작을 그대로 둔다 — supervisor 인스턴스여도 바뀌지 않는다.
  faq·notice `detail`·product_qna `delete` 는 `supervisor=True` 일 때만 supervisor(그 외 user), order_subscription_bill `list` 는 user,
  order_subscription_request `list`/`detail` 은 `project_id` 가 있을 때만 supervisor(그 외 user).
* 공통 계층에 `fixed_role_headers(role, headers=None)`, `user_or_supervisor_role()` 를 추가했다.

#### 커머스 `BOOTPAY-SDK-VERSION` 을 패키지 버전과 일치 (단일 출처)

* 커머스 요청이 `1.0.0` 고정값을 보내던 것을 `BootpayBackend.SDK_VERSION`(패키지 버전)에서 가져오도록 바꿨다. `BootpayCommerceResource.SDK_VERSION` 속성 이름은 유지한다.

#### 뱅크알람 `deposit.accounts`·`deposit.detail` 멱등키 인자 추가 (ruby parity)

* `accounts(idempotency_key=None)`, `detail(deposit_id, idempotency_key=None)` — 지정한 키를 `Idempotency-Key` 로 보내고, 미지정시 자동 생성한다(기존 호출 호환).

#### 빈 id 로 상세 메서드를 부르면 목록이 돌아오던 문제 수정 (ruby `79594ea` parity)

* `order.detail('')` 처럼 id 가 비면 경로가 `orders/` 나 `orders//purchases` 가 되어 서버가 목록·다른 endpoint 로 라우팅해 오류 없이 엉뚱한 응답이 왔다.
* 커머스 공통 계층(`BootpayCommerceResource._entrypoints`)에서 경로(쿼리스트링 제외)가 비었거나 `/` 로 끝나거나 `//` 를 포함하면 요청하지 않고 `ValueError('요청 경로에 빈 id 가 있습니다: ...')` 를 낸다. get/post/put/delete/multipart/get_raw 모두 해당한다. 모듈별 id 필수 검사(`ValueError('..._id is required')`)는 그대로 유지한다.

#### 주문 발송 정보 조회·발송처리 추가 (ruby `b762095` parity)

* `commerce.order.purchases(order_number, idempotency_key=None)` — `GET /v1/orders/{order_number}/purchases`. 발주(배송) 단위 운송장·택배사·배송추적 상태·이력을 조회한다. 주문번호(order_number) 기준이다(order_id 아님).
* `commerce.order.update_purchases(order_number, purchases, idempotency_key=None)` — `PUT /v1/orders/{order_number}/purchases`. 본문은 `{'purchases': [...]}` (항목: `order_purchase_number`·`status` 필수, `chosen_product_option_id`·`delivery_type`·`delivery_company_code`·`tracking_number` 선택). 한 번에 최대 50건.
* 두 메서드 모두 `BOOTPAY-ROLE` 은 `user` 로 고정하고, `Idempotency-Key` 는 미지정시 자동 생성한다.

#### 가입 이메일 인증 대기 상태 조회 — `commerce.user.user_authenticate` (ruby `eb76d9c` parity)

* `user_authenticate(user_standby_id, verification_context=None, idempotency_key=None)` — `GET /v1/users/authenticate/{user_standby_id}`.
  `verification_context` 는 값이 있을 때만 쿼리로 싣는다. 다른 회원 API 와 같이 `BOOTPAY-ROLE: user` 와 `Idempotency-Key`(미지정시 자동 생성)를 보낸다.
  서버는 이 조회에 스코프 검사를 걸지 않는다. 기존 `authentication_data(stand_id)` 는 `user_authenticate` 로 위임하는 호환용 별칭이 됐다(deprecated) — 이제 `BOOTPAY-ROLE: user`·`Idempotency-Key` 를 함께 보낸다.

### 2.10.1

#### 청구서 생성 `BOOTPAY-ROLE` 을 user 로 고정 (nodejs `40b5d45` parity)

`invoice.create(invoice, idempotency_key=None)` 가 인스턴스 role 을 그대로 실어, manager·supervisor 로 둔 인스턴스에서 부르면
401 `API_ROLE_NOT_SUPPORT(-50)` 로 실패했다. 서버 스코프는 `user:invoice_create` 뿐이다(dev 실측: user 만 스코프 통과).
이제 list·detail·notify 와 같이 항상 `user` 로 보내고 `Idempotency-Key` 를 싣는다(미지정시 자동 생성). 인스턴스 role 은 바뀌지 않는다.

### 2.10.0

#### 뱅크알람 입금대기 API 5종 — `commerce.deposit`

가맹점 서버가 아직 입금되지 않은 주문을 등록하면, 판매자 폰의 입금 알림 중 금액·입금자명이 맞는 것을
뱅크알람이 그 주문에 연결해 입금을 확인하고 입금 웹훅으로 알린다.

* `accounts()` — `GET /v1/sdk/deposits/accounts`. 판매자 입금 계좌 목록(첫 계좌가 대표, `primary: true`).
* `webhook_secret()` — `POST /v1/sdk/deposits/webhook_secret`. 웹훅 서명 비밀값을 새로 발급한다.
  ⚠️ 원문은 이 응답에서만 오고, 부를 때마다 바뀐다.
* `create(params)` — `POST /v1/sdk/deposits`. `merchant_order_id` · `price` · `depositor` 필수,
  `order_name`(미지정시 '무통장 입금') · `memo` · `buyer_name` · `buyer_phone` · `buyer_email` · `account_id` · `webhook_url` ·
  `notify`(구매자 알림톡, 유료) 선택. 같은 `merchant_order_id` 로 금액·입금자명·계좌가 같은 재호출은 기존 주문을 돌려주고,
  하나라도 다르면 `18110` 으로 거절된다.
* `detail(id)` / `cancel(id)` — `GET` · `DELETE /v1/sdk/deposits/{id}`. id 는 가맹점 주문번호 또는 부트페이 주문번호이며
  경로 구분자가 섞일 수 있어 URL 인코딩한다. 빈 id 는 요청 전에 `ValueError` 로 거절한다.
* 전부 supervisor scope(`order_deposit_*`)라 인스턴스 role 과 무관하게 `BOOTPAY-ROLE: supervisor` 로 나간다.
  `Idempotency-Key` 는 다른 커머스 요청처럼 미지정 시 자동 생성한다.
* 웹훅 이벤트 상수 `BANK_DEPOSIT_WEBHOOK_EVENT_*`(400~407)와 응답 타입 `CommerceDeposit` 을 추가했다.
* 테스트: `tests/commerce` mock transport 계약에 경로·동사·role·멱등 키·compact 본문을 고정했고,
  실행 스크립트 `deposit_*.py` 5종을 추가했다.

#### 입점사 지급 요청 API 3종 — `commerce.payout`

* `create(params)` — `POST /v1/sdk/payouts`. `sub_seller_id` · 정수 `amount` · `merchant_payout_id` 필수,
  `order_number` · `payout_date` 선택. `None`과 `idempotency_key`는 본문에서 제외한다.
* `detail(id, idempotency_key=None)` — `GET /v1/sdk/payouts/{id}`. 가맹점 지급 번호와 지급 항목 id를 모두 받으며
  id는 단일 경로 세그먼트로 인코딩한다.
* `list(params=None)` — `GET /v1/sdk/payouts`. 상태·입점사·지급일 범위·페이지 필터를 전달하고,
  서버 기본값을 SDK가 주입하지 않는다. 응답은 전체 개수 래퍼 없는 `CommercePayout` 배열이다.
* 세 API 모두 인스턴스 role을 바꾸지 않고 요청만 `BOOTPAY-ROLE: supervisor`로 보내며,
  명시하지 않은 `Idempotency-Key`는 호출마다 새 UUID를 만든다.
* 문자열 지급 상태 10종과 nullable `order_number` · `last_code` · `last_message`를 타입에 반영하고,
  네트워크 없는 mock 계약 테스트와 `BOOTPAY_TEST_PAYOUT_LIVE=true` 가드 예제 3종을 추가했다.

#### 상품 API role 봇 동기화 (`9a8bb2bf`)

* 상품 API 요청 role을 `manager`에서 `user`로 맞췄다. 서버 scope가 `user:product_*`라 manager 전송은 `401 API_ROLE_NOT_SUPPORT(-50)`를 냈다.
* 요청별 헤더만 `user`로 보내며 SDK 인스턴스의 현재 role은 바꾸지 않는다.

#### `alimtalk_webhook.update` 에 `retry_count` 추가 (Ruby SDK parity)

웹훅 전송 실패 시 건별로 몇 번까지 재시도할지 지정할 수 있다.

* `retry_count` — 1~25 사이의 정수이고 기본값은 10 이다. 범위를 벗어나면 `11304` 로 거부된다.
* 생략하면 저장된 기존 값을 그대로 유지한다 — 기존 호출의 동작은 그대로다.

전송 이력(`alimtalk_webhook.deliveries`)의 `retry_count`·`max_retry` 로 실제 재시도 횟수를 확인할 수 있다.

### 2.9.0

#### 게시판 API 28종 추가 — FAQ · 공지사항 · 1:1문의 · 상품문의 · 상품평 (Ruby SDK parity)

`/v1/faqs` · `/v1/notices` · `/v1/inquiries` · `/v1/product-qnas` · `/v1/reviews` 를 다루는 모듈 5종을 추가했다.
요청마다 `BOOTPAY-ROLE` 을 명시해서 보내므로, 클라이언트 role(`as_supervisor()` 등)과 무관하게
endpoint 가 요구하는 권한으로 나간다.

* `faq` — `list`/`faqs` · `detail` · `create` · `update` · `delete`. 등록·수정·삭제는 supervisor 전용이고,
  조회는 `supervisor=True` 일 때만 `view='all'` 로 비공개 FAQ 까지 본다.
  ⚠️ 고객 모드는 몰 FAQ 사용여부가 꺼져 있으면 `BOARD_FEATURE_DISABLED` 로 거절된다.
* `notice` — `list`/`notices` · `detail` · `create` · `update` · `delete`. FAQ 와 같은 규칙이고
  `is_notice`(상단 고정)가 더 있다.
* `inquiry` — `list` · `detail` · `create` · `update` · `delete` · `answer`.
  회원 모드는 `user_id`·`login_id`·`user_jwt` 중 하나로 회원을 정해 본인 문의만 보고,
  `supervisor=True` 면 몰 전체(이때 `user_id` 는 작성 회원 필터)다. `answer` 는 supervisor 전용이다.
  ⚠️ `answered` 는 `'true'`/`'false'` 소문자 문자열로 나간다 — 파이썬 `str(False)` 의 `'False'` 를 그대로 보내면
  Rails 가 참으로 읽어 "미답변만" 필터가 조용히 뒤집힌다.
* `product_qna` — `list` · `detail` · `create` · `update` · `delete` · `answer`.
  회원(`user_jwt` 등) 또는 비회원(`guest_name` + `guest_password`) 작성을 모두 받는다.
  고객 모드 목록은 `product_id` 가 필수이고, `supervisor=True` + `view='all'` 이면 몰 전체(숨김 포함)다.
  ⚠️ `delete` 의 `guest_password` 는 URL 쿼리가 아니라 **본문**으로 보낸다.
* `product_review` — `list` · `detail` · `create` · `update` · `delete` · `reply`.
  `create` 는 구매확정 주문의 상품에만 쓸 수 있고 `images` 는 사진 URL 최대 5개다(파일 업로드 아님).
  ⚠️ `update` 의 `images` 는 통째로 교체라 `[]` 는 "모두 삭제"다 — 그래서 `[]` 도 지우지 않고 그대로 싣는다.
  수정은 작성 후 7일 이내만 가능하고(`REVIEW_EDIT_TIME_EXPIRED`), `reply`(판매자 답글)는 supervisor 전용이다.
  상품 상세의 공개 상품평 목록은 종전대로 `GET /v1/products/{product_id}/reviews` 를 쓴다.

모듈 메서드는 파이썬 이름(`list`·`detail`·`create` …)과 Ruby SDK 와 같은 이름(`faqs`·`faq_detail`·`faq_create` …)을
모두 받는다 — 동기화 파이프라인 호환용 별칭이다.

### 2.8.3

#### `alimtalk_send.send` · `bulk` 에 `webhook_url` 추가 (Ruby SDK parity)

발송 건별로 결과 웹훅을 받을 주소를 지정할 수 있다. 주면 발송 성공·실패·문자 대체발송·예약취소 웹훅이
**그 주소로만** 가고 프로젝트 웹훅 설정(`alimtalk_webhook.update`)은 쓰이지 않는다.
`https` 만 허용하며 2,000자를 넘으면 3028 로 거부된다. 서명은 프로젝트 시크릿으로 하므로,
설정 없이 시크릿만 필요하면 `alimtalk_webhook.rotate_secret` 으로 발급받는다.

* `send` — 이 한 건의 웹훅 주소다. ⚠️ 같은 `ref_id` 로 이미 접수·성공한 건을 다시 요청하면
  멱등 때문에 기존 접수가 그대로 돌아와 **새 주소는 무시된다**.
* `bulk` — 요청 단위 하나다(수신자별이 아니다). 이 요청으로 나간 모든 수신자 건의 결과가 그 주소로 간다.
  형식이 틀리면(`https` 아님·2,000자 초과) 요청 전체가 3028 로 거부된다.

생략하면 종전처럼 프로젝트 웹훅 설정을 따른다 — 기존 호출의 동작은 그대로다.

### 2.8.2

#### 알림톡 API 를 메시지 API 호스트로 (Ruby SDK parity)

알림톡 API(`alimtalk/*`)는 이제 커머스 API(`api.bootapi.com/v1`)가 아니라 메시지 API 가 받는다 — 경로에 `/v1` 이 없다.
경로·파라미터·응답은 그대로이고 호스트만 달라서, 알림톡 모듈은 그대로 두고 `BootpayCommerceResource._api_base_url` 에서 요청 경로로 주소를 가른다.
옛 주소(`/v1/alimtalk/*`)는 410 으로 응답한다.

| mode | 알림톡 | 그 외 |
|---|---|---|
| development | `https://dev-m.bootapi.com` | `https://dev-api.bootapi.com/v1` |
| stage | `https://stage-m.bootapi.com` | `https://stage-api.bootapi.com/v1` |
| production | `https://message.bootapi.com` | `https://api.bootapi.com/v1` |

* `set_message_api_url(url)` — 알림톡(메시지 API) 주소를 바꾼다.

### 2.8.1

#### `request_cash_receipt` 의 `pg` 를 선택 파라미터로 (Ruby SDK parity)

별건 현금영수증 발행에서 `pg` 기본값을 `''` 에서 `None` 으로 바꿨다.
빈 문자열은 "PG 를 지정하지 않았다"가 아니라 **이름이 빈 PG 를 지정했다**는 뜻으로 서버에 전달돼,
PG 를 넘기고 싶지 않아도 넘길 수밖에 없었다. 이제 생략하면 `pg: null` 로 나가고
서버가 프로젝트에 설정된 기본 PG 로 발행한다. `pg` 를 명시하던 기존 호출의 동작은 그대로다.

### 2.8.0

#### 알림톡 v1 API 35종 추가 (Ruby SDK parity)

`/v1/alimtalk/*` 를 다루는 모듈 7종을 추가했다. 전부 `BOOTPAY-ROLE: user` 로 나간다 (알림톡 스코프 키가 전부 `user:alimtalk_*`).

* `alimtalk_send` — `send` · `bulk` · `cancel`. ⚠️ **실제로 카카오톡이 발송되고 과금된다. 샌드박스가 없다.**
  멱등은 `ref_id` 로만 성립한다 — 같은 (프로젝트, `ref_id`) 재요청은 기존 receipt 를 돌려주고 실패한 건만 재발송된다.
  ⚠️ `fallback` 은 **미지정(`None`)과 `False` 가 다르다** — `None` 은 프로젝트 기본값, `False` 는 명시적으로 끄는 값이라 `False` 는 그대로 전송한다.
* `alimtalk_message` — `list` · `stats` · `detail`. **유료** 알림톡만 조회된다. 기간 기본값 30일 / 최대 폭 92일이고, 초과분은 거부가 아니라 시작일을 당겨 잘라내므로 실제 구간은 응답의 `period` 로 확인한다.
* `alimtalk_sender` — `categories` · `otp` · `create` · `list` · `detail` · `release` · `variable_examples`. ⚠️ `otp` 는 관리자폰으로 문자를 실제 발송하고 `create` 는 카카오에 발신프로필을 실제 등록한다. 등록 시 그룹키 등록까지 서버가 하므로 공식 템플릿은 별도 채택 없이 바로 발송된다.
* `alimtalk_template` — `list` · `create` · `detail` · `update` · `delete` · `register` · `inspect` · `export` · `image` · `highlight_image`.
  ⚠️ `create` 는 `register: False` 를 주지 않으면 **생성 즉시 대행사·카카오에 실제 등록**된다. `update` 는 부분 수정이 아니라 보내지 않은 필드가 nil 로 덮어써진다.
  `detail` 의 `sync` 는 **서버 기본값이 true** 라 초안 조회에는 `sync=False` 를 권장한다.
* `alimtalk_official` — `list` · `recommend` · `detail`. 부트페이가 미리 승인받아 둔 카탈로그라 검수 없이 즉시 발송된다. 채택 endpoint 는 서버에서 비활성화되어 SDK 에 두지 않는다.
* `alimtalk_optout` — `list` · `create` · `check` · `release`. 발송 판정과 같은 축(전역 + 내 프로젝트)으로 다룬다. ⚠️ 전역 건은 조회는 되지만 해제되지 않고 `global_blocked: True` 로 알려 준다 — "지웠는데 여전히 막히는" 상태를 응답으로 드러내기 위함이다.
* `alimtalk_webhook` — `detail` · `update` · `test` · `rotate_secret` · `deliveries`. ⚠️ **주문·구독 통합 웹훅(`webhook.send_test`)과 완전히 별개 endpoint 다** — 알림톡 이벤트를 기존 주문 웹훅 URL 로 태우면 수신 서버가 모르는 payload 를 받아 기존 연동이 깨진다. 이벤트 코드는 `ALIMTALK_WEBHOOK_EVENT_*` 상수로 노출한다.

#### 알림톡에 Idempotency-Key 를 붙이지 않는다

서버가 알림톡 API 에서는 이 헤더를 읽지 않는다. invoice/product 처럼 무조건 붙이면 서버가 주지 않는 멱등 보장을 주는 것처럼 보여서, 알림톡 모듈만 예외로 뺐다.

#### 전송 계층 보강

* `BootpayCommerceResource.get_raw` 추가 — JSON 이 아닌 본문을 파싱하지 않고 `{'body':, 'content_type':, 'status':}` 로 돌려준다. `alimtalk_template.export(format='csv')` 가 쓴다. 공용 `get` 은 응답을 무조건 `response.json()` 으로 파싱해서, **성공한 요청(200)이 파싱 예외로 실패로 보고**되던 것을 막는다. 그래서 `export` 의 SDK 기본 format 은 서버 기본(csv)이 아니라 **json** 이다.
* `BootpayCommerceResource.post_multipart_file` 추가 — 서버가 필드명을 정해 둔 단일 파일 업로드용(`image`). 기존 `post_multipart` 는 Rails 배열 규약(`images[0]`, `images[1]` ...) 전용이라 그대로 쓰면 서버가 파일을 찾지 못한다. 파일 경로(str)와 열린 파일 객체를 모두 받는다.
* 쿼리스트링의 bool 은 소문자 `true`/`false` 로 직렬화한다 — `urlencode` 의 `'False'` 는 Rails boolean 캐스팅에서 **참**으로 읽혀 `sync=false` 가 `sync=true` 로 뒤집힌다.

### 2.7.0

#### `product.list` 의 조회 필터를 서버 실제 계약에 맞춤

서버(`v1/products_controller#index`)가 읽는 것은 **page · limit · keyword · category_id · ex_uid · sort** 뿐인데,
``product.list()`` 은 정작 그중 `category_id` · `ex_uid` · `sort` 를 **보내지 않고**, 서버가 읽지 않는
`type` · `period_type` · `s_at` · `e_at` · `category_code` 만 보내고 있었다.
필터가 걸린 줄 알았는데 전체 목록이 돌아오는, `member_type` → `membership_type` 과 같은 조용한 실패였다.

- ``ProductListParams`` 에 **`category_id` / `ex_uid` / `sort`** 추가 — 서버가 읽는 값이라 이제 실제로 필터가 걸린다.
- 서버가 읽지 않는 `type` / `period_type` / `s_at` / `e_at` / `category_code` 는 **전송은 그대로 유지**하되(기존 호출 보호) 무시된다는 경고를 문서에 달았다.
  `type` 은 서버의 상품 타입 필터가 문자열(`subscription`/`discount`/`normal`)이라 이 숫자 필드와 값 체계 자체가 다르다.
- ⚠️ `keyword` 는 **26-08-26 서버 변경부터** 실제로 적용된다 (그 이전 배포본에서는 무시된다).
  같은 라운드에서 `GET /v1/products` 의 `sort` 가 항상 무시되던 서버 버그도 함께 고쳤다 — SDK 쪽 변경은 없다.


#### SDK 누락 파라미터 추가 (Ruby SDK parity)

서버는 읽고 있었는데 SDK 에 인자가 없어 쓸 수 없던 파라미터들을 채웠다. 요청 경로·동사·scope 는 모두 변경 없다.

* `order.list` — `order_subscription_ids` / `subscription_billing_type` 로 구독 계약별·결제유형별 필터. `order_subscription_ids` 는 `status` 와 같이 콤마로 join 해서 보낸다 (서버는 콤마 문자열·배열 모두 수용). 값이 비었을 때 `status=` / `payment_status=` 를 실어 보내지 않는다.
* `order_subscription.list` — `order_number` 추가. 주문번호로 구독을 역조회한다.
* `order_subscription.update` — `memo` 추가. 변경이력(SUBSCRIPTION_ACTION_UPDATE)에 남길 사유다.
* `product.products` — `ex_uid` 추가. 외부 UID 로 상품을 찾는다 (`v1/products_controller#index` 가 읽는다).
* `product.lookup_product` — `user_jwt` 추가. `Bootpay-User-JWT` 헤더를 붙여 회원 컨텍스트로 조회한다 — 이제 `product_detail` 과 동작이 같다.
* `user.list` — ⚠️ **회원등급 필터 키 정정.** 서버(`v1/users_controller#index`)가 읽는 이름은 `membership_type` 인데 `member_type` 을 보내고 있어 등급 필터가 **에러 없이 조용히 무시**되고 전체 목록이 돌아왔다. 이제 `membership_type` 으로 보낸다. 기존 호출 호환을 위해 `member_type` 인자는 남기고 `membership_type` 으로 매핑한다 (둘 다 주면 `membership_type` 우선).

### 2.6.0

#### 구독 가격 변경 · 범위로 회차조정 (Ruby SDK parity)

* `order_subscription.update` 에 `price` 추가 — 회차별 결제 금액의 **기준금액**이다. 바꾸면 결제예정(READY) 회차의 청구액이 즉시 다시 계산되고, 이후 회차도 이 금액으로 만들어진다. 이미 결제된 회차는 그대로다. 0 이하는 받지 않는다. 특정 회차만 가감하려면 `order_subscription_adjustment.create` 를 쓴다.
* `order_subscription_adjustment.create` 에 `duration_from` / `duration_to` / `is_unlimited` 추가 — 회차 지정 방법이 3가지가 되었다.
  * `duration: 5` → 5회차 한 건만
  * `duration_from: 3, duration_to: 7` → 3~7회차 각각 한 건씩 (총 5건)
  * `duration_from: 3, is_unlimited: True` → 3회차부터 계약 끝까지 (레코드는 1건, `duration_to` 는 무시)
  * 상한은 계약 총회차이며, 총회차가 무제한인 계약은 60회차까지다. 이미 결제가 끝난 회차는 거절되고, 범위 중 한 회차라도 최종 금액이 음수면 전부 거절된다(부분 반영 없음).
* 요청 경로·동사·scope 는 변경 없다 (`PUT order_subscriptions/{id}` · `POST order_subscriptions/{id}/adjustments`, 둘 다 supervisor).

### 2.5.0

#### Commerce scope(BOOTPAY-ROLE) 정합성 (동작 변경)

서버(commerce-api)가 `scope_invalid!` 로 supervisor / manager scope 를 요구하는 10개 엔드포인트가 `BOOTPAY-ROLE: user` 로 나가고 있었다. 요청 단위로 올바른 scope 를 붙인다. Java SDK 3.3.0 · Ruby SDK 와 같은 규약이다.

- `order_subscription` — `supervisor_approve` / `supervisor_reject` / `supervisor_terminate` / `supervisor_pause` / `supervisor_resume` → **supervisor**
- `category` — `create` / `update` / `destroy` → **supervisor**
- `user_group` — `user_create` / `user_delete` → **manager**

부수 효과로 이 10개 호출에 `Idempotency-Key` 가 자동 부착된다 (다른 supervisor 메서드·Ruby SDK 와 동일). 요청 경로·바디는 변경 없다.
⚠️ 그동안 이 API 들은 올바른 키로도 scope 오류로 거절됐다. 우회하려고 role 을 직접 조작하던 코드가 있다면 제거해도 된다.

- 파라미터 dict 에 `idempotency_key` (optional) 를 추가했다. 지정하면 그 값이 `Idempotency-Key` 헤더로 나가고 바디에는 실리지 않는다. `category.destroy(category_id, idempotency_key=None)` / `user_group.user_create(user_group_id, user_id, idempotency_key=None)` / `user_group.user_delete(...)` 는 선택 인자로 받는다.
- `tests/commerce/test_wire_format.py` 에 10개 엔드포인트의 scope·Idempotency-Key 회귀 테스트를 추가했다.

### 2.4.0
* NodeJS SDK 2.9.0 parity.
* PG: 우선순위(순차) 결제 빌링키 조회 `lookup_sequential_billing_key(widget_key, billing_key, user_id)` 추가 — `GET subscribe/sequential_billing_key/{billing_key}?widget_key=&user_id=` (쿼리 값 URL 인코딩).
* Commerce: 신규 모듈 추가
  * `mall_setting` — `get_mall_setting`/`detail` (`GET mall-setting`), `update_mall_setting`/`update` (`PUT mall-setting`). supervisor 전용, update 는 flatten 바디에 None 값 미전송.
  * `webhook` — `send_test` (`POST webhook/test`, `header_content_type` 파라미터).
* Commerce: 수시결제(온디맨드) charge_key 결제/해지 추가 (supervisor 전용)
  * `order_subscription.supervisor_charge` (`POST order_subscriptions/charge`) / `supervisor_charge_revoke` (`DELETE order_subscriptions/charge`).
  * charge_key 는 body 로만 전송 (URL/query 금지 — 액세스 로그 노출 방지). `Idempotency-Key` 헤더 자동 생성 (`idempotency_key` 인자로 직접 지정 가능).
* Commerce: 쇼핑몰(V1 Mall API) 회원/상품 endpoint 추가
  * `user.user_login` (`POST users/login`) / `user_session` (`GET users/session`) / `user_logout` (`DELETE users/session`) / `user_join` (`POST users/join`) / `user_join_check` (`GET users/join/{type}?pk=`) / `uid_exist` (`GET users/join/uid-exist?pk=`).
  * 세션이 필요한 호출은 회원 JWT 를 `Bootpay-User-JWT` 헤더로 전달 (값이 있을 때만 부착).
  * `product.products` (`GET products` — page/limit 기본 1/20, category_id/sort/user_jwt 지원) / `product_detail(product_id, user_jwt)`.
* Commerce: `order_subscription.request_ing` 에 `purchase`(중도인수) / `transfer`(이전·승계) 추가.
* Commerce: multipart 전송 정정 — `product.create` 는 이미지 경로 배열이 있으면 multipart/form-data, 없으면 JSON 전송. Rails 는 반복 `images` 를 배열로 받지 않으므로 `images[0]`, `images[1]` … 인덱싱. Content-Type 은 requests 가 생성한 boundary 포함 값을 그대로 사용.
* Commerce: 인자·응답 규약 정정
  * `invoice.list` 응답은 `{ items, total }` 이 아니라 `{ list, count }` — 타입 정정, `limit` 기본값 24, `cs_type`/`user_id`/`product_type`/`css_at`/`cse_at` 파라미터 추가.
  * `invoice.notify` 의 `send_types` 를 선택 인자로 변경 (미전달시 서버가 빈 배열로 처리).
  * `order_cancel.approve`/`reject`/`withdraw` 인자명을 `order_cancellation_request_id` 로 통일 (구 이름 `order_cancel_request_history_id` 도 계속 지원).
  * `order_subscription_adjustment.delete` 는 대상 ID 를 query 가 아니라 body 로 전송. `update` 에 `adjustments` 배열 지원 (서버는 duration 회차 단위 교체).
  * `user_group.limit` 에 `limit_month_purchase`/`limit_week_purchase` 추가 (서버 정식 인자명; `update` 로는 한도가 반영되지 않는다).
  * `order.list` 에 `search_date_from`/`search_date_to` 추가 (`css_at`/`cse_at` 는 서버 별칭으로 계속 지원).
  * `order_subscription.list` 에 `search_date_from`/`search_date_to`/`status` 추가.
  * `order_subscription_request.list` 에 `order_subscription_id`/`user_id`/`user_group_id` 추가.
  * `order_subscription_bill.list` — page/limit 기본값 1/20 상시 전송, `Idempotency-Key` 자동 생성 (`idempotency_key` 인자로 직접 지정 가능), user role.
  * multipart 전송의 bool 값은 소문자 `'true'`/`'false'` 로 직렬화 — 기존 `str()` 방식의 `"False"` 는 Rails 가 true 로 캐스팅하는 위험이 있었다.
* Commerce: 서버가 요구하는 `BOOTPAY-ROLE` scope 를 endpoint 별로 명시 — 상품 쓰기/그룹 한도는 `manager`, 구독 계약변경·조정항목·요청 승인·supervisor_charge·mall_setting 은 `supervisor`, 나머지는 `user`.
  * `order_subscription_request.list`/`detail` 은 `project_id` 가 있으면 `supervisor`, 없으면 `user`.
  * 요청별로 지정된 role 헤더를 공통 계층이 덮어쓰지 않도록 수정.
  * `store.get_store`/`get_store_detail` 에 `Idempotency-Key` 헤더 부착 (인자로 직접 지정 가능).
* 테스트 인프라: 라이브 API 테스트는 `BOOTPAY_ENV=development` 일 때만 실행 (그 외에는 skip) — 무인자 pytest 실행이 production 을 호출하지 않도록 게이트 추가. wire-format(HTTP mock) 테스트 스위트 신설.

### 2.3.0
* 인증: client_key/secret_key Basic Auth 지원 (PG + Commerce 공통).
  * 기존 application_id/private_key Bearer 방식 하위 호환 유지.
  * `BootpayBackend(client_key=..., secret_key=..., mode=...)` 키워드 인자 추가 — application_id/private_key 와 같이 쓸 경우 ck/sk 가 우선.
  * ck/sk 모드는 매 요청 자동 Basic Auth 헤더 부착 — `get_access_token()` 은 합성 응답 (`{access_token: '', expire_in: 0}`) 을 반환하며 `request/token` 호출이 발생하지 않음.
* Commerce: `BootpayCommerce` 의 모든 호출이 ck/sk 로 Basic Auth 사용.
* `get_user_wallets`, `request_wallet_payment` `DeprecationWarning` 처리 — 다음 메이저 버전에서 제거 예정.
* 테스트 인프라: `.env` / `BOOTPAY_AUTH_MODE=new|legacy` / `BOOTPAY_ENV` 토글로 ck/sk · legacy 양쪽 검증. `tests/pg/test_legacy_compatibility.py` 단위 테스트 추가 (HTTP mock 기반).

### 2.2.0
* Commerce API 추가
* 테스트 코드 구조 개선 (config 기반)

### 2.1.2
* 배송등록 api 필드 수정 

### 2.1.1
* 배송등록 api 필드 추가 

### 2.1.0
* 빌링키로 결제 api 추가 

### 2.0.9 
- 빌링키로 빌링키 조회 api 추가 
- 계좌자동이체를 위한 api 추가 

### 2.0.8
- 정기결졔 예약시 metadata 필드 추가

### 2.0.7
- 예약 조회 기능 개발

### 2.0.6
- 본인인증 REST API 요청 기능 추가 

### 2.0.5
- 현금영수증 API 추가

### 2.0.4
- setup.py python_requires, install_requires metadata update 

### 2.0.3
- v2 api update 

### 1.0.5
- 정기결제 예약 api에서 excute_at 오탈자 수정, bankcode import 버그 수정 

### 1.0.4
- 정기결제 예약 api에서 excute_at 파라미터 순서 변경 

### 1.0.3
- 정기결제 예약 api 오타 수정 및 사용자 토큰 발급 데이터 포맷 변경 

### 1.0.2
- subscribe_billing_reserve 함수의 파라미터가 변경되었습니다 

### 1.0.1
- change log 및 주석이 상세하게 추가되었습니다 

### 1.0.0
- subscribe_billing_reserve 함수의 파라미터 순서가 변경되었습니다 
