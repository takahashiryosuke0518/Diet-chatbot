import re
from enum import Enum
from linebot.v3.webhooks import MessageEvent

# ===== リッチメニューの送信文字列（完全一致）=====
CMD_WEIGHT_RECORD = "体重を記録する"
CMD_MENU_TODAY = "今日の献立を聞く"
CMD_EXERCISE_TODAY = "今日の運動を聞く"

# 任意：活動量を後から変更したいとき用（リッチメニューに置かなくても手入力でOK）
CMD_ACTIVITY_SET = "活動量を変更する"

class Step(str, Enum):
    WAIT_SEX = "WAIT_SEX"
    WAIT_HEIGHT = "WAIT_HEIGHT"
    WAIT_WEIGHT = "WAIT_WEIGHT"
    WAIT_AGE = "WAIT_AGE"
    WAIT_ACTIVITY = "WAIT_ACTIVITY"          # 追加
    WAIT_WEIGHT_UPDATE = "WAIT_WEIGHT_UPDATE"
    DONE = "DONE"

# プロトタイプ用（再起動で消えます）
USER_STORE: dict[str, dict] = {}

_FW_TO_HW = str.maketrans({
    "０":"0","１":"1","２":"2","３":"3","４":"4",
    "５":"5","６":"6","７":"7","８":"8","９":"9",
    "．":".","－":"-","，":",","　":" "
})

def parse_number(text: str) -> float | None:
    t = (text or "").strip().translate(_FW_TO_HW).lower()
    t = t.replace("cm", "").replace("kg", "").replace("歳", "").replace("才", "")
    t = t.replace("ｃｍ", "").replace("ｋｇ", "")
    t = t.replace(",", " ")
    m = re.search(r"(-?\d+(\.\d+)?)", t)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None

def parse_sex(text: str) -> str | None:
    t = (text or "").strip().lower()
    if t in {"男性", "男", "m", "male", "man"}:
        return "male"
    if t in {"女性", "女", "f", "female", "woman"}:
        return "female"
    return None

def sex_label(sex: str) -> str:
    return "男性" if sex == "male" else "女性"

def parse_activity_level(text: str) -> str | None:
    """
    返り値: "low" / "normal" / "high" / None
    """
    t = (text or "").strip().lower()
    # 数字でも選べるように
    if t in {"1", "低い", "低め", "少ない", "軽い", "low"}:
        return "low"
    if t in {"2", "ふつう", "普通", "通常", "normal", "mid", "medium"}:
        return "normal"
    if t in {"3", "高い", "高め", "多い", "active", "high"}:
        return "high"
    return None

def activity_label(level: str) -> str:
    return {"low": "低い", "normal": "ふつう", "high": "高い"}.get(level, "ふつう")

def ask_activity_text() -> str:
    return (
        "普段の活動量を教えてください．\n"
        "1) 低い：座り仕事中心，運動習慣なし\n"
        "2) ふつう：通学通勤や立ち仕事がある，時々運動\n"
        "3) 高い：ほぼ毎日運動，身体をよく動かす仕事\n"
        "番号（1/2/3）か，文字（低い／ふつう／高い）で入力してください．"
    )

def get_user_key(event: MessageEvent) -> str:
    src = getattr(event, "source", None)
    uid = getattr(src, "user_id", None)
    if uid:
        return uid
    sid = getattr(src, "group_id", None) or getattr(src, "room_id", None) or "unknown"
    return f"{getattr(src, 'type', 'source')}:{sid}"

def bmi_value(height_cm: float, weight_kg: float) -> float:
    h_m = height_cm / 100.0
    return weight_kg / (h_m * h_m)

def ensure_user(user_id: str) -> dict:
    if user_id not in USER_STORE:
        USER_STORE[user_id] = {"step": Step.WAIT_SEX}
    return USER_STORE[user_id]

def onboarding_reply(user_id: str, user_text: str) -> str | None:
    """
    オンボーディング中／体重更新中／活動量設定中なら返信文字列を返す．
    DONE状態で通常会話へ進める場合はNone．
    """
    text = (user_text or "").strip()

    # リセット
    if text in {"リセット", "reset", "RESET"}:
        USER_STORE[user_id] = {"step": Step.WAIT_SEX}
        return "初期化しました．性別を入力してください（男性／女性）．"

    user = ensure_user(user_id)
    step = user.get("step", Step.WAIT_SEX)

    # 既存ユーザで activity_level が無い場合は，まず活動量を聞く
    if step == Step.DONE and "activity_level" not in user:
        user["step"] = Step.WAIT_ACTIVITY
        return "活動量が未登録です．\n" + ask_activity_text()

    # DONE時：体重更新開始
    if step == Step.DONE and text == CMD_WEIGHT_RECORD:
        user["step"] = Step.WAIT_WEIGHT_UPDATE
        return "今日の体重(kg)を入力してください（例：65.2）．"

    # DONE時：活動量変更（任意）
    if step == Step.DONE and text == CMD_ACTIVITY_SET:
        user["step"] = Step.WAIT_ACTIVITY
        return ask_activity_text()

    # 性別
    if step == Step.WAIT_SEX:
        sx = parse_sex(text)
        if sx is None:
            return "性別を入力してください（男性／女性）．例：男性"
        user["sex"] = sx
        user["step"] = Step.WAIT_HEIGHT
        return f"性別は{sex_label(sx)}ですね．次に身長(cm)を入力してください（例：170）．"

    # 身長
    if step == Step.WAIT_HEIGHT:
        h = parse_number(text)
        if h is None or not (100 <= h <= 230):
            return "身長(cm)を数字で入力してください（例：170）．"
        user["height_cm"] = float(h)
        user["step"] = Step.WAIT_WEIGHT
        return f"身長は{h:.0f}cmですね．次に体重(kg)を入力してください（例：65.2）．"

    # 体重
    if step == Step.WAIT_WEIGHT:
        w = parse_number(text)
        if w is None or not (20 <= w <= 300):
            return "体重(kg)を数字で入力してください（例：65.2）．"
        user["weight_kg"] = float(w)
        user["step"] = Step.WAIT_AGE
        return f"体重は{w:.1f}kgですね．次に年齢を入力してください（例：22）．"

    # 年齢
    if step == Step.WAIT_AGE:
        a = parse_number(text)
        if a is None or not (10 <= a <= 110):
            return "年齢を数字で入力してください（例：22）．"
        user["age"] = int(a)
        user["step"] = Step.WAIT_ACTIVITY
        return "ありがとうございます．最後に，" + ask_activity_text()

    # 活動量
    if step == Step.WAIT_ACTIVITY:
        lvl = parse_activity_level(text)
        if lvl is None:
            return "入力が読み取れませんでした．\n" + ask_activity_text()

        user["activity_level"] = lvl
        user["step"] = Step.DONE

        # ★追加：話題管理の初期化
        user["focus"] = "free"
        user["focus_turns"] = 0

        # （以下既存の登録完了メッセージ生成）
        h = float(user["height_cm"])
        w = float(user["weight_kg"])
        a = int(user["age"])
        bmi = bmi_value(h, w)
        sx = user.get("sex", "male")

        return (
            f"登録できました．性別{sex_label(sx)}，身長{h:.0f}cm，体重{w:.1f}kg，年齢{a}歳，活動量{activity_label(lvl)}です．\n"
            f"BMIは{bmi:.1f}です．\n"
            "リッチメニューから「今日の献立を聞く」「今日の運動を聞く」「体重を記録する」を選べます．"
        )

    # 体重更新
    if step == Step.WAIT_WEIGHT_UPDATE:
        w = parse_number(text)
        if w is None or not (20 <= w <= 300):
            return "体重(kg)を数字で入力してください（例：65.2）．"
        user["weight_kg"] = float(w)
        user["step"] = Step.DONE

        h = float(user["height_cm"])
        bmi = bmi_value(h, float(w))
        return (
            f"体重を{float(w):.1f}kgで更新しました．BMIは{bmi:.1f}です．\n"
            "必要なら「今日の献立を聞く」で食事提案を更新できます．"
        )

    return None

