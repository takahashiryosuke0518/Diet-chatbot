def bmi_value(height_cm: float, weight_kg: float) -> float:
    h_m = height_cm / 100.0
    return weight_kg / (h_m * h_m)

def bmi_class(b: float) -> str:
    if b < 18.5:
        return "low"
    if b < 25.0:
        return "normal"
    if b < 30.0:
        return "high"
    return "very_high"

def sex_label(sex: str) -> str:
    return "男性" if sex == "male" else "女性"

def activity_label(level: str) -> str:
    return {"low": "低い", "normal": "ふつう", "high": "高い"}.get(level, "ふつう")

def walk_minutes_by_activity(level: str) -> tuple[int, int]:
    if level == "low":
        return (10, 20)
    if level == "high":
        return (30, 40)
    return (20, 30)

def sets_by_activity(level: str) -> int:
    if level == "low":
        return 1
    if level == "high":
        return 3
    return 2

def build_light_exercise_plan(user: dict) -> str:
    sx = user.get("sex", "male")
    h = float(user["height_cm"])
    w = float(user["weight_kg"])
    a = int(user["age"])
    lvl = user.get("activity_level", "normal")

    b = round(bmi_value(h, w), 1)
    cls = bmi_class(b)

    low_impact_note = ""
    pushup = "壁腕立て伏せ"
    squat = "椅子スクワット"
    abs_ex = "デッドバグ（仰向けで手足を交互に動かす）"

    if cls in {"high", "very_high"} or a >= 65:
        low_impact_note = "膝や腰に負担が出やすいので，ジャンプ系は避けて「ゆっくり・浅め」から始めます．"
        pushup = "壁腕立て伏せ（きつければ壁に近づく）"
        squat = "椅子スクワット（椅子に軽く座る深さ）"
        abs_ex = "膝立て腹筋（反動なし）またはデッドバグ"

    walk_min, walk_max = walk_minutes_by_activity(lvl)
    sets = sets_by_activity(lvl)

    header = f"運動提案（{sex_label(sx)}，{a}歳，BMI {b}，活動量{activity_label(lvl)}）です．"
    guideline = "目安：散歩などの有酸素＋自重筋トレ（週2日以上）で健康維持を狙います．"
    if a >= 65:
        guideline += "高齢者はバランス系も週3日以上が目安です．"

    today_menu = (
        f"【今日の軽めメニュー（器具なし・{walk_min}〜{walk_max}分＋筋トレ）】\n"
        f"1) 散歩：{walk_min}〜{walk_max}分（会話できるくらいの速さ）．\n"
        f"2) {squat}：8〜12回 × {sets}セット（ゆっくり）．\n"
        f"3) {pushup}：6〜12回 × {sets}セット．\n"
        f"4) プランク：20〜30秒 × {sets}セット（きつければ膝つき）．\n"
        f"5) {abs_ex}：8〜12回 × {sets}セット．\n"
        "6) 仕上げ：ふくらはぎ上げ 10回 × 2セット＋軽いストレッチ．"
    )

    weekly = (
        "【続けやすい1週間の型】\n"
        "・散歩：週5日（まずは短くてもOK）．\n"
        "・自重筋トレ：週2〜3日（上の2)〜5)だけでもOK）．\n"
    )
    if a >= 65:
        weekly += "・バランス：週3日（片脚立ち10〜20秒×左右2回を，壁や椅子の近くで）．\n"

    caution = (
        "【注意】\n"
        "・痛み，強い息切れ，めまいが出たら中止して休みます．\n"
        "・持病がある場合や治療中の場合は，運動の可否を医療者に確認してください．"
    )

    parts = [header, guideline, low_impact_note, today_menu, weekly, caution]
    return "\n".join([p for p in parts if p.strip()])

