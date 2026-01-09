# import requests
# from app.utils import config

# _token_cache = {"token": None}

# def _login_get_token() -> str:
#     r = requests.post(
#         config.AUTH_LOGIN_URL,
#         json={"username": config.API_USERNAME, "password": config.API_PASSWORD},
#         timeout=5,
#     )
#     r.raise_for_status()
#     token = r.json().get("accessToken")
#     if not token:
#         raise RuntimeError("Login ok but missing accessToken")
#     return token

# def post_check(payload: dict, timeout_sec: int = 3) -> bool:
#     """
#     Send plate result to NestJS /check (save history => FE History sees it)
#     """
#     try:
#         token = _token_cache["token"]
#         if not token:
#             token = _login_get_token()
#             _token_cache["token"] = token

#         headers = {"Authorization": f"Bearer {token}"}
#         r = requests.post(config.CHECK_URL, json=payload, headers=headers, timeout=timeout_sec)

#         # token hết hạn / sai -> login lại 1 lần
#         if r.status_code == 401:
#             token = _login_get_token()
#             _token_cache["token"] = token
#             headers = {"Authorization": f"Bearer {token}"}
#             r = requests.post(config.CHECK_URL, json=payload, headers=headers, timeout=timeout_sec)

#         return 200 <= r.status_code < 300

#     except Exception:
#         return False
