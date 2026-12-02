"""마켓플레이스(리셀러) API — /v2/reseller/...

리셀러 본인의 client_key/secret_key 로 부른다 (매 요청 Basic Auth). 하위 셀러 프로젝트의 키가 아니다.
요청 본문은 넘긴 인자만 보낸다 — 넘기지 않은 인자는 빠지고, None 은 null 로 그대로 간다(값 비우기).

@comment_by ehowlsla
"""
import urllib.parse


class _Unset:
    def __repr__(self):
        return '_UNSET'

    def __bool__(self):
        return False


_UNSET = _Unset()


def _body(**fields):
    """_UNSET 이 아닌 값만 남긴다. None 은 그대로 보낸다."""
    return {key: value for key, value in fields.items() if value is not _UNSET}


def _query(**fields):
    """쿼리는 _UNSET · None · 빈 문자열 · 빈 list 를 뺀다."""
    return {key: value for key, value in fields.items()
            if value is not _UNSET and value is not None and value != '' and value != [] and value != ()}


def _required(value, name, allow_empty=False):
    """필수값이 None · 빠짐 · 빈(공백뿐인) 문자열이면 요청 전에 막는다.
    allow_empty 면 None · 빠짐만 막는다(웹훅 url 의 빈 문자열은 「끄기」)."""
    if value is None or value is _UNSET:
        raise ValueError(f'{name} 값이 없습니다.')
    if not allow_empty and isinstance(value, str) and value.strip() == '':
        raise ValueError(f'{name} 값이 없습니다.')


def _segment(value):
    if value is None or value is _UNSET or str(value).strip() == '':
        raise ValueError('요청 경로에 빈 id 가 있습니다.')
    return urllib.parse.quote(str(value), safe='')


class BootpayResellerMixin:
    """마켓플레이스(리셀러) API 34종. BootpayBackend 에 섞여 들어간다.

    반환은 다른 PG 메서드와 같다 — 응답 dict, 실패는 ``{'error_code', 'message'}`` dict.
    예외는 요청 전에 막는 경우에만 난다 — 인증 정보 누락(ValueError/RuntimeError),
    빈 경로 id · 필수값 누락(ValueError).
    """

    # 하위 가맹점 생성 — 타임아웃 15초 이상 권장
    def create_seller(self, primary_key, company_name, email, owner_name=_UNSET, manager_name=_UNSET, regist_no=_UNSET,
                      phone=_UNSET, homepage=_UNSET, zip=_UNSET, address1=_UNSET, address2=_UNSET, send_email=_UNSET,
                      project=_UNSET, resources=_UNSET):
        """project: {name, unit, real, timezone, desc}, resources: [{pg, method, sandbox, resource}]"""
        return self._reseller_request('post', 'reseller/seller', data=_body(
            primary_key=primary_key, company_name=company_name, email=email, owner_name=owner_name,
            manager_name=manager_name, regist_no=regist_no, phone=phone, homepage=homepage, zip=zip,
            address1=address1, address2=address2, send_email=send_email, project=project, resources=resources))

    # 하위 가맹점 목록
    def list_sellers(self, page=_UNSET, limit=_UNSET):
        return self._reseller_request('get', 'reseller/seller', params=_query(page=page, limit=limit))

    # 하위 가맹점 조회
    def lookup_seller(self, provider_id):
        return self._reseller_request('get', f'reseller/seller/{_segment(provider_id)}')

    # 하위 가맹점 정보 수정 — 넘긴 인자만 바뀐다. None · 빈 문자열은 값을 비운다(company_name 제외)
    def update_seller(self, provider_id, company_name=_UNSET, email=_UNSET, regist_no=_UNSET, owner_name=_UNSET,
                      manager_name=_UNSET, phone=_UNSET, homepage=_UNSET, zip=_UNSET, address1=_UNSET, address2=_UNSET,
                      mail_order_sales_number=_UNSET, information_manager_name=_UNSET, biz_tel=_UNSET, biz_email=_UNSET):
        return self._reseller_request('put', f'reseller/seller/{_segment(provider_id)}', data=_body(
            company_name=company_name, email=email, regist_no=regist_no, owner_name=owner_name,
            manager_name=manager_name, phone=phone, homepage=homepage, zip=zip, address1=address1,
            address2=address2, mail_order_sales_number=mail_order_sales_number,
            information_manager_name=information_manager_name, biz_tel=biz_tel, biz_email=biz_email))

    # 리셀러 본인 정보
    def lookup_reseller_me(self):
        return self._reseller_request('get', 'reseller/me')

    # 하위 가맹점의 프로젝트 목록
    def list_seller_apps(self, provider_id, page=_UNSET, limit=_UNSET):
        _required(provider_id, 'provider_id')
        return self._reseller_request('get', 'reseller/seller/app',
                                      params=_query(provider_id=provider_id, page=page, limit=limit))

    # 프로젝트 조회
    def lookup_seller_app(self, app_id):
        return self._reseller_request('get', f'reseller/seller/app/{_segment(app_id)}')

    # 프로젝트 생성 — real 을 넘기지 않으면 서버 기본(비실물). 타임아웃 15초 이상 권장
    def create_seller_app(self, provider_id, name=_UNSET, desc=_UNSET, unit=_UNSET, real=_UNSET, timezone=_UNSET,
                          resources=_UNSET):
        return self._reseller_request('post', 'reseller/seller/app', data=_body(
            provider_id=provider_id, name=name, desc=desc, unit=unit, real=real, timezone=timezone,
            resources=resources))

    # 커머스 연결 재시도 (멱등, 본문 없음)
    def retry_seller_app_commerce(self, app_id):
        return self._reseller_request('put', f'reseller/seller/app/commerce/{_segment(app_id)}')

    # 커머스 웹훅 조회
    def lookup_commerce_webhook(self, app_id):
        return self._reseller_request('get', f'reseller/seller/app/commerce/{_segment(app_id)}/webhook')

    # 커머스 웹훅 설정 — url 은 필수, 빈 문자열이면 끈다
    def update_commerce_webhook(self, app_id, url, events=_UNSET):
        path = f'reseller/seller/app/commerce/{_segment(app_id)}/webhook'
        _required(url, 'url', allow_empty=True)
        return self._reseller_request('put', path, data=_body(url=url, events=events))

    # 프로젝트 결제수단 목록
    def list_seller_app_payment_methods(self, app_id):
        return self._reseller_request('get', f'reseller/seller/app/{_segment(app_id)}/payment-methods')

    # PG · 결제수단 · 필요한 키 목록
    def list_pgs(self, pg=_UNSET):
        return self._reseller_request('get', 'reseller/pgs', params=_query(pg=pg))

    # 결제 설정 잠금 (리셀러 잠금)
    def update_seller_app_payment_lock(self, app_id, locked):
        return self._reseller_request('put', f'reseller/seller/app/{_segment(app_id)}/payment-lock',
                                      data={'locked': locked})

    # 알림톡 이용료 잔액 · 대납 현황
    def lookup_reseller_billing(self, s_at=_UNSET, e_at=_UNSET, page=_UNSET, limit=_UNSET):
        return self._reseller_request('get', 'reseller/billing',
                                      params=_query(s_at=s_at, e_at=e_at, page=page, limit=limit))

    # 프로젝트 키 목록
    def list_seller_app_key_chains(self, app_id):
        return self._reseller_request('get', f'reseller/seller/app/key-chain/{_segment(app_id)}')

    # 프로젝트 키 발급 — secret_key 는 이 응답에서만 평문
    def create_seller_app_key_chain(self, app_id, target, name, is_supervisor=_UNSET, api_scopes=_UNSET,
                                    expires_at=_UNSET):
        return self._reseller_request('post', 'reseller/seller/app/key-chain', data=_body(
            app_id=app_id, target=target, name=name, is_supervisor=is_supervisor, api_scopes=api_scopes,
            expires_at=expires_at))

    # 프로젝트 키 폐기 — app_id · target 은 쿼리
    def revoke_seller_app_key_chain(self, key_chain_id, app_id, target):
        path = f'reseller/seller/app/key-chain/{_segment(key_chain_id)}'
        _required(app_id, 'app_id')
        _required(target, 'target')
        return self._reseller_request('delete', path, params=_query(app_id=app_id, target=target))

    # 키에 줄 수 있는 범위(scope) 목록
    def list_key_chain_scopes(self, target):
        _required(target, 'target')
        return self._reseller_request('get', 'reseller/scopes', params=_query(target=target))

    # 키 재발급 — 기존 키는 즉시 차단된다
    def reissue_seller_app_keys(self, app_id, target):
        _required(app_id, 'app_id')
        _required(target, 'target')
        return self._reseller_request('post', 'reseller/seller/app/keys/reissue',
                                      data={'app_id': app_id, 'target': target})

    # 결제수단 리소스 갱신 (PATCH) — 같은 pg+method 의 resource 는 통째로 덮어쓴다
    def update_seller_payment_resources(self, app_id, resources):
        return self._reseller_request('patch', f'reseller/seller/app/resource/{_segment(app_id)}',
                                      data={'resources': resources})

    # 프로젝트 · 가맹점 멤버 초대
    def member_invite(self, app_id, email, level=_UNSET, provider_level=_UNSET):
        return self._reseller_request('post', 'reseller/invite', data=_body(
            app_id=app_id, email=email, level=level, provider_level=provider_level))

    # 등록 폼 세션 발급 — token 은 이 응답에서만
    def create_onboarding_session(self, provider_id, kind, mode=_UNSET, pg_wait_id=_UNSET, allowed_pgs=_UNSET,
                                  allowed_methods=_UNSET, app_id=_UNSET, prefill=_UNSET, locked=_UNSET,
                                  return_url=_UNSET, brand=_UNSET):
        return self._reseller_request('post', f'reseller/seller/{_segment(provider_id)}/onboarding/session',
                                      data=_body(kind=kind, mode=mode, pg_wait_id=pg_wait_id,
                                                 allowed_pgs=allowed_pgs, allowed_methods=allowed_methods,
                                                 app_id=app_id, prefill=prefill, locked=locked,
                                                 return_url=return_url, brand=brand))

    # 등록(신청서) 상태 목록
    def list_seller_onboardings(self, provider_id, onboarding_id=_UNSET):
        return self._reseller_request('get', f'reseller/seller/{_segment(provider_id)}/onboarding',
                                      params=_query(onboarding_id=onboarding_id))

    # 신청서 접수 — idempotency_key 는 Idempotency-Key 헤더로 간다
    def submit_seller_onboarding(self, provider_id, pg_alias, agreements, idempotency_key=None, **fields):
        """fields: company_name · seller_type · regist_no · corp_reg_no · owner_name · business_type ·
        business_item · biz_email · biz_tel · name · email · phone · site_url · real_type · file_ids ·
        business_license · bank_code 등 신청서 칸. 넘긴 칸만 보낸다."""
        headers = {'Idempotency-Key': idempotency_key} if idempotency_key else None
        return self._reseller_request('post', f'reseller/seller/{_segment(provider_id)}/onboarding',
                                      data=dict(_body(**fields), pg_alias=pg_alias, agreements=agreements),
                                      headers=headers)

    # 신청서 보완 · 재제출 — 넘긴 칸만 바뀐다
    def update_seller_onboarding(self, provider_id, onboarding_id, agreements, **fields):
        """fields: pg_alias · file_ids · remove_business_license · 24a 와 같은 신청서 칸."""
        return self._reseller_request(
            'put', f'reseller/seller/{_segment(provider_id)}/onboarding/{_segment(onboarding_id)}',
            data=dict(_body(**fields), agreements=agreements))

    # 사업자등록증 업로드 허가 — 업로드 자체는 upload_url 로 따로 올린다
    def create_seller_file_grant(self, provider_id, kind, app_id=_UNSET):
        return self._reseller_request('post', f'reseller/seller/{_segment(provider_id)}/files/grant',
                                      data=_body(kind=kind, app_id=app_id))

    # 약관 목록 — 응답이 최상위 list 다. codes 는 쉼표 문자열 또는 list
    def list_agreements(self, codes=_UNSET):
        if isinstance(codes, (list, tuple)):
            codes = ','.join(codes)
        return self._reseller_request('get', 'reseller/agreements', params=_query(codes=codes))

    # 신청서 서류 목록
    def list_onboarding_documents(self, provider_id, onboarding_id):
        return self._reseller_request(
            'get', f'reseller/seller/{_segment(provider_id)}/onboarding/{_segment(onboarding_id)}/documents')

    # 서류 원문 내려받기 — {'data': bytes, 'content_type', 'filename'}. 실패 · 2xx 라도 JSON 응답은 오류 dict
    def download_onboarding_document(self, provider_id, onboarding_id, kind):
        return self._reseller_request(
            'get',
            f'reseller/seller/{_segment(provider_id)}/onboarding/{_segment(onboarding_id)}/documents/{_segment(kind)}',
            binary=True)

    # 리셀러 웹훅 조회
    def lookup_reseller_webhook(self):
        return self._reseller_request('get', 'reseller/webhook')

    # 리셀러 웹훅 설정 — 보낸 값으로 전체를 바꾼다. 비밀만 바꿀 때도 현재 url · events 를 같이 보낸다
    def update_reseller_webhook(self, url, events=_UNSET, rotate_secret=_UNSET):
        _required(url, 'url', allow_empty=True)
        return self._reseller_request('put', 'reseller/webhook',
                                      data=_body(url=url, events=events, rotate_secret=rotate_secret))

    # 리셀러 알림톡 채널을 하위 프로젝트에 연결
    def link_alimtalk_channel(self, ksp_id, app_ids):
        return self._reseller_request('post', 'reseller/alimtalk/channel/link',
                                      data={'ksp_id': ksp_id, 'app_ids': app_ids})

    # 테스트 가맹점 삭제 — 개발 환경 전용, 성공하면 빈 본문 200 → {}
    def test_destroy_provider(self, provider_id):
        return self._reseller_request('delete', f'reseller/test/seller/{_segment(provider_id)}')
