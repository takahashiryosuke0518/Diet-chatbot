import re

# 健康関連ワード（ゆるく拾う）
_HEALTH_PATTERNS = [
    r"献立|食事|栄養|カロリー|kcal|たんぱく|タンパク|蛋白|脂質|炭水化物|糖質|食物繊維|水分|塩分|ビタミン|ミネラル",
    r"BMI|体重|減量|増量|維持|ダイエット|間食|朝食|昼食|夕食|外食",
    r"運動|散歩|ウォーキング|歩(く|き)|筋トレ|自重|スクワット|腕立て|腹筋|プランク|ストレッチ|有酸素|体力|睡眠",
    r"活動量|PAL|METs|メッツ",
]

_HEALTH_RE = re.compile("|".join(f"(?:{p})" for p in _HEALTH_PATTERNS), re.IGNORECASE)

# いったん脱線扱いしない短文
_NEUTRAL_RE = re.compile(
    r"^(こんにちは|こんばんは|おはよう|ありがとう|了解|わかった|OK|おk|yes|no|はい|いいえ|すごい|なるほど|うん|ええ|草|w|笑|😊|👍|🙏|！|!|？|\?|…|\.)+$",
    re.IGNORECASE,
)

def _norm(text: str) -> str:
    return (text or "").strip()

def is_health_related(text: str) -> bool:
    t = _norm(text)
    if not t:
        return True
    return _HEALTH_RE.search(t) is not None

def is_neutral_short(text: str) -> bool:
    t = _norm(text)
    if not t:
        return True
    # 短い相づちや挨拶は脱線扱いしない
    if len(t) <= 6 and _NEUTRAL_RE.match(t):
        return True
    return _NEUTRAL_RE.match(t) is not None

def tick_focus(user: dict) -> None:
    """
    献立/運動モードの継続回数を1つ減らす．0になったら解除する．
    """
    turns = int(user.get("focus_turns", 0) or 0)
    if turns <= 0:
        user["focus_turns"] = 0
        return
    turns -= 1
    user["focus_turns"] = turns
    if turns <= 0:
        user["focus"] = "free"

def set_focus(user: dict, focus: str, turns: int = 6) -> None:
    user["focus"] = focus
    user["focus_turns"] = int(turns)

def detect_topic_off(user: dict, user_text: str) -> bool:
    """
    直前が献立/運動の支援中（focus_turns>0）で，かつ健康関連でない場合にTrue．
    """
    focus = user.get("focus", "free")
    turns = int(user.get("focus_turns", 0) or 0)
    if focus not in {"diet", "exercise"}:
        return False
    if turns <= 0:
        return False

    if is_neutral_short(user_text):
        return False
    if is_health_related(user_text):
        return False
    return True

def build_redirect_message(user: dict) -> str:
    focus = user.get("focus", "free")
    if focus == "diet":
        return (
            "いまは食事（献立）のサポート中です．話題が少し逸れたようなので，健康の話に戻しますね．\n"
            "リッチメニューの「今日の献立を聞く」または「今日の運動を聞く」から選んでください．"
        )
    if focus == "exercise":
        return (
            "いまは運動のサポート中です．話題が少し逸れたようなので，健康の話に戻しますね．\n"
            "リッチメニューの「今日の運動を聞く」または「今日の献立を聞く」から選んでください．"
        )
    return "リッチメニューから「今日の献立を聞く」または「今日の運動を聞く」を選んでください．"

