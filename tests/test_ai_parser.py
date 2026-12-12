"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------

@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("【登記】|【雨傘】|圖書館。", "我在圖書館撿到一把傘", "action", "登記"),   # AI 多了符號
    ("認領|未知|未知", "我要認領 3 號", "item_id", 3),                          # 編號從原話抓
    ("查詢|耳機|教室", "有人撿到耳機嗎", "category", "耳機"),                    # 正常類別
    ("查詢|耳機|月球", "有人撿到耳機嗎", "location", "未知"),                    # 地點不在清單
])
def test_parse_reply_basic(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected

# ---------------- 第二輪：邊界與錯誤情況 ----------------

# 編號只從使用者的原話抓，不採用 AI 回覆裡的數字
@pytest.mark.parametrize("reply, user_text, expected", [
    ("認領|未知|未知 7", "我要認領 3 號", 3),     # AI 回覆有別的數字
    ("認領|未知|未知", "我要認領 12 號", 12),     # 兩位數
    ("認領|未知|未知", "我要認領三號", None),     # 國字編號抓不到
    ("查詢|耳機|教室", "有人撿到耳機嗎", None),   # 原話沒有數字
])
def test_parse_reply_item_id(reply, user_text, expected):
    assert ai_parser.parse_reply(reply, user_text)["item_id"] == expected


# AI 的類別欄有兩個類別時，取最早出現的那一個
def test_parse_reply_two_categories_takes_first():
    result = ai_parser.parse_reply("查詢|雨傘水壺|教室", "找東西")
    assert result["category"] == "雨傘"


def test_parse_reply_two_categories_takes_first_reversed():
    result = ai_parser.parse_reply("查詢|水壺雨傘|教室", "找東西")
    assert result["category"] == "水壺"


# AI 少回欄位或沒回覆時，缺的欄位都是「未知」
@pytest.mark.parametrize("reply, field, expected", [
    ("查詢|耳機", "location", "未知"),
    ("查詢", "category", "未知"),
    ("查詢", "location", "未知"),
    ("", "action", "未知"),
    ("", "category", "未知"),
    ("", "location", "未知"),
    ("|雨傘|圖書館", "action", "未知"),           # AI 沒說動作，不能預設成查詢
])
def test_parse_reply_missing_fields(reply, field, expected):
    assert ai_parser.parse_reply(reply, "隨便說說")[field] == expected


# 動作不在允許清單裡，當作未知
def test_parse_reply_invalid_action():
    assert ai_parser.parse_reply("亂講|雨傘|圖書館", "隨便")["action"] == "未知"


# 關鍵字版假 AI：整句話判成什麼動作、類別、地點
@pytest.mark.parametrize("user_text, expected_reply", [
    ("有人撿到學生證嗎", "查詢|學生證|未知"),
    ("我在操場撿到一個水壺", "登記|水壺|操場"),
    ("我要認領 3 號", "認領|未知|未知"),
    ("幫我推薦晚餐", "未知|未知|未知"),
])
def test_keyword_ask(user_text, expected_reply):
    ask = ai_parser.make_keyword_ask()
    assert ask(user_text) == expected_reply

# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("0", "0"),
    ("２０２６年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected