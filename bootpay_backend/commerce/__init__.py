# Commerce API
from .commerce_resource import BootpayCommerceResource
from .modules import (
    UserModule,
    UserGroupModule,
    ProductModule,
    InvoiceModule,
    OrderModule,
    OrderCancelModule,
    OrderSubscriptionModule,
    OrderSubscriptionBillModule,
    OrderSubscriptionAdjustmentModule,
    StoreModule,
    CategoryModule,
    CouponModule,
    PointModule,
    CartModule,
    OrderSubscriptionRequestModule,
    MallSettingModule,
    WebhookModule,
    DepositModule,
    PayoutModule,
    FaqModule,
    NoticeModule,
    InquiryModule,
    ProductQnaModule,
    ProductReviewModule,
    AlimtalkMessageModule,
    AlimtalkOfficialModule,
    AlimtalkOptoutModule,
    AlimtalkSendModule,
    AlimtalkSenderModule,
    AlimtalkTemplateModule,
    AlimtalkWebhookModule
)
from .types import *


class BootpayCommerce(BootpayCommerceResource):
    """
    Bootpay Commerce API 클라이언트

    사용 예시:
    ```python
    from bootpay_backend.commerce import BootpayCommerce

    commerce = BootpayCommerce(
        client_key='your_client_key',
        secret_key='your_secret_key',
        mode='production'  # 'development', 'stage', 'production'
    )

    # 액세스 토큰 발급
    token_response = commerce.get_access_token()

    # 사용자 목록 조회
    users = commerce.user.list({'page': 1, 'limit': 10})

    # Role 설정 (메서드 체이닝 지원)
    commerce.as_manager()
    products = commerce.product.list()
    ```
    """

    def __init__(self, client_key: str = None, secret_key: str = None, mode: str = 'production'):
        """
        BootpayCommerce 초기화

        :param client_key: Commerce API 클라이언트 키
        :param secret_key: Commerce API 시크릿 키
        :param mode: 환경 ('development', 'stage', 'production')
        """
        super().__init__()
        if client_key is not None or secret_key is not None:
            self.set_configuration(client_key, secret_key, mode)
        self._init_modules()

    def _init_modules(self):
        """모듈 초기화"""
        self.user = UserModule(self)
        self.user_group = UserGroupModule(self)
        self.product = ProductModule(self)
        self.invoice = InvoiceModule(self)
        self.order = OrderModule(self)
        self.order_cancel = OrderCancelModule(self)
        self.order_subscription = OrderSubscriptionModule(self)
        self.order_subscription_bill = OrderSubscriptionBillModule(self)
        self.order_subscription_adjustment = OrderSubscriptionAdjustmentModule(self)
        self.store = StoreModule(self)
        self.category = CategoryModule(self)
        self.coupon = CouponModule(self)
        self.point = PointModule(self)
        self.cart = CartModule(self)
        self.order_subscription_request = OrderSubscriptionRequestModule(self)
        self.mall_setting = MallSettingModule(self)
        self.webhook = WebhookModule(self)
        self.deposit = DepositModule(self)
        self.payout = PayoutModule(self)
        # 게시판 계열 (FAQ·공지사항·1:1문의·상품문의·상품평)
        self.faq = FaqModule(self)
        self.notice = NoticeModule(self)
        self.inquiry = InquiryModule(self)
        self.product_qna = ProductQnaModule(self)
        self.product_review = ProductReviewModule(self)
        # 알림톡 (/alimtalk 계열 — 메시지 API 호스트) — 주문·구독 웹훅과 별개다
        self.alimtalk_message = AlimtalkMessageModule(self)
        self.alimtalk_official = AlimtalkOfficialModule(self)
        self.alimtalk_optout = AlimtalkOptoutModule(self)
        self.alimtalk_send = AlimtalkSendModule(self)
        self.alimtalk_sender = AlimtalkSenderModule(self)
        self.alimtalk_template = AlimtalkTemplateModule(self)
        self.alimtalk_webhook = AlimtalkWebhookModule(self)

    def get_access_token(self):
        """
        액세스 토큰 발급
        client_key/secret_key로 인증

        :return: {'access_token': str, 'expired_at': str}
        """
        response = self.post_with_basic_auth('request/token', {
            'client_key': self.client_key,
            'secret_key': self.secret_key
        })

        if response.get('access_token'):
            self.set_token(response['access_token'])

        return response

    def with_token(self):
        """
        토큰을 발급받아 설정합니다. (메서드 체이닝 지원)

        :return: self
        """
        self.get_access_token()
        return self

    def get_current_token(self) -> str:
        """
        현재 설정된 토큰을 반환합니다.

        :return: 현재 토큰
        """
        return self.get_token()

    def has_token(self) -> bool:
        """
        토큰이 설정되어 있는지 확인합니다.

        :return: 토큰 설정 여부
        """
        token = self.get_token()
        return token is not None and token != ''

    def with_role(self, role: str):
        """
        현재 role을 설정합니다. (메서드 체이닝 지원)

        :param role: 설정할 role
        :return: self
        """
        self.set_role(role)
        return self

    def as_user(self):
        """
        일반 사용자 role로 설정합니다.

        :return: self
        """
        return self.with_role('user')

    def as_manager(self):
        """
        매니저 role로 설정합니다.

        :return: self
        """
        return self.with_role('manager')

    def as_partner(self):
        """
        파트너 role로 설정합니다.

        :return: self
        """
        return self.with_role('partner')

    def as_vendor(self):
        """
        벤더 role로 설정합니다.

        :return: self
        """
        return self.with_role('vendor')

    def as_supervisor(self):
        """
        슈퍼바이저 role로 설정합니다.

        :return: self
        """
        return self.with_role('supervisor')

    def get_current_role(self) -> str:
        """
        현재 role을 반환합니다.

        :return: 현재 role
        """
        return self.get_role()

    def clear_role(self):
        """
        role을 기본값(user)으로 초기화합니다.

        :return: self
        """
        self.set_role('user')
        return self


__all__ = [
    'BootpayCommerce',
    'BootpayCommerceResource',
    'UserModule',
    'UserGroupModule',
    'ProductModule',
    'InvoiceModule',
    'OrderModule',
    'OrderCancelModule',
    'OrderSubscriptionModule',
    'OrderSubscriptionBillModule',
    'OrderSubscriptionAdjustmentModule',
    'StoreModule',
    'CategoryModule',
    'CouponModule',
    'PointModule',
    'CartModule',
    'OrderSubscriptionRequestModule',
    'MallSettingModule',
    'WebhookModule',
    'DepositModule',
    'PayoutModule',
    'FaqModule',
    'NoticeModule',
    'InquiryModule',
    'ProductQnaModule',
    'ProductReviewModule',
    'AlimtalkMessageModule',
    'AlimtalkOfficialModule',
    'AlimtalkOptoutModule',
    'AlimtalkSendModule',
    'AlimtalkSenderModule',
    'AlimtalkTemplateModule',
    'AlimtalkWebhookModule',
    # Types
    'ListParams',
    'CommerceAddress',
    'CommerceAddressInstruction',
    'CommerceUserGroupRef',
    'CommerceUser',
    'UserListParams',
    'UserTokenResponse',
    'UserLoginResponse',
    'CommerceUserGroup',
    'CORPORATE_TYPE_INDIVIDUAL',
    'CORPORATE_TYPE_CORPORATE',
    'UserGroupListParams',
    'UserGroupLimitParams',
    'UserGroupAggregateTransactionParams',
    'CommerceProductOption',
    'CommerceSubscriptionSetting',
    'CommerceProduct',
    'ProductListParams',
    'ProductStatusParams',
    'INVOICE_SEND_TYPE_SMS',
    'INVOICE_SEND_TYPE_KAKAO',
    'INVOICE_SEND_TYPE_EMAIL',
    'INVOICE_SEND_TYPE_PUSH',
    'CommerceInvoiceItem',
    'CommerceInvoiceProduct',
    'CommerceInvoice',
    'InvoiceListParams',
    'InvoiceCreateParams',
    'SUBSCRIPTION_BILLING_TYPE_NONE',
    'SUBSCRIPTION_BILLING_TYPE_EACH',
    'SUBSCRIPTION_BILLING_TYPE_GROUP',
    'CommerceChosenProductOption',
    'CommerceOrderCancellationRequestHistory',
    'CommerceOrder',
    'OrderListParams',
    'OrderCancelListParams',
    'CancelProduct',
    'CancelOrderSubscriptionBill',
    'RequestCancelParameter',
    'OrderCancelParams',
    'OrderCancelActionParams',
    'CommerceOrderCancelRequestHistory',
    'CommerceOrderSubscription',
    'OrderSubscriptionListParams',
    'OrderSubscriptionUpdateParams',
    'OrderSubscriptionPauseParams',
    'OrderSubscriptionResumeParams',
    'OrderSubscriptionTerminationParams',
    'CalcTerminateFeeResponse',
    'CommerceOrderSubscriptionBill',
    'OrderSubscriptionBillListParams',
    'SUBSCRIPTION_ADJUSTMENT_TYPE_PERIOD_DISCOUNT',
    'CommerceOrderSubscriptionAdjustment',
    'OrderSubscriptionAdjustmentUpdateParams',
    'SupervisorOrderSubscriptionApproveParams',
    'SupervisorOrderSubscriptionRejectParams',
    'SupervisorOrderSubscriptionTerminateParams',
    'SupervisorOrderSubscriptionPauseParams',
    'SupervisorOrderSubscriptionResumeParams',
    'CommerceCategory',
    'CategoryCreateParams',
    'CategoryUpdateParams',
    'CommerceCoupon',
    'CouponListParams',
    'CouponDownloadParams',
    'PointBalance',
    'PointTransaction',
    'PointTransactionsResponse',
    'PointTransactionsParams',
    'CartItemPayload',
    'ShippingAddressPayload',
    'OrderPreviewParams',
    'DeliveryGroupItem',
    'DeliveryGroup',
    'AppliedCouponSnapshot',
    'OrderPreviewSummary',
    'OrderPreviewUnavailableItem',
    'OrderPreviewResponse',
    'OrderSubscriptionRequest',
    'OrderSubscriptionRequestListParams',
    'OrderSubscriptionRequestUpdateParams',
    'InvoiceListResponse',
    'OrderCancelWithdrawParams',
    'OrderSubscriptionPurchaseParams',
    'OrderSubscriptionTransferParams',
    'SupervisorOrderSubscriptionChargeParams',
    'SupervisorOrderSubscriptionChargeRevokeParams',
    'OrderSubscriptionChargeResponse',
    'OrderSubscriptionChargeRevokeResponse',
    'MallProductListParams',
    'MallUserLoginParams',
    'MallUserJoinParams',
    'MallUserJoinCheckType',
    'MallUserSessionResponse',
    'MallSettingUpdateParams',
    'CommerceMallSetting',
    'SendTestWebhookParams',
    # Deposit Types
    'DepositAccount',
    'DepositAccountsResponse',
    'DepositWebhookSecretResponse',
    'DepositNotifyParams',
    'DepositCreateParams',
    'DepositNotice',
    'DepositNotify',
    'CommerceDeposit',
    'BANK_DEPOSIT_WEBHOOK_EVENT_RECEIVED',
    'BANK_DEPOSIT_WEBHOOK_EVENT_MATCHED',
    'BANK_DEPOSIT_WEBHOOK_EVENT_AMBIGUOUS',
    'BANK_DEPOSIT_WEBHOOK_EVENT_UNMATCHED',
    'BANK_DEPOSIT_WEBHOOK_EVENT_CONFIRMED_MANUALLY',
    'BANK_DEPOSIT_WEBHOOK_EVENT_EXPIRED',
    'BANK_DEPOSIT_WEBHOOK_EVENT_CANCELLED',
    'BANK_DEPOSIT_WEBHOOK_EVENT_REVERTED',
    # Payout Types
    'PayoutStatus',
    'PayoutCreateParams',
    'PayoutListParams',
    'CommercePayout',
    # Alimtalk Types
    'ALIMTALK_WEBHOOK_EVENT_SEND_REQUESTED',
    'ALIMTALK_WEBHOOK_EVENT_SEND_SUCCESS',
    'ALIMTALK_WEBHOOK_EVENT_SEND_FAILED',
    'ALIMTALK_WEBHOOK_EVENT_SEND_CANCELED',
    'ALIMTALK_WEBHOOK_EVENT_FALLBACK_SENT',
    'ALIMTALK_WEBHOOK_EVENT_TEMPLATE_APPROVED',
    'ALIMTALK_WEBHOOK_EVENT_TEMPLATE_REJECTED',
    'ALIMTALK_WEBHOOK_EVENT_OPTOUT_CREATED',
    'AlimtalkMessageListParams',
    'AlimtalkMessageStatsParams',
    'AlimtalkOfficialListParams',
    'AlimtalkOfficialRecommendParams',
    'AlimtalkOptoutListParams',
    'AlimtalkOptoutCreateParams',
    'AlimtalkOptoutCheckParams',
    'AlimtalkSendParams',
    'AlimtalkSendRecipient',
    'AlimtalkSendBulkParams',
    'AlimtalkSenderOtpParams',
    'AlimtalkSenderCreateParams',
    'AlimtalkTemplateListParams',
    'AlimtalkTemplateCreateParams',
    'AlimtalkTemplateUpdateParams',
    'AlimtalkTemplateExportParams',
    'AlimtalkWebhookUpdateParams',
    'AlimtalkWebhookDeliveryListParams',
]
