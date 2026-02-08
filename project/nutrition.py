from typing import Any, Dict, Tuple

def bmr_mifflin(sex: str, height_cm: float, weight_kg: float, age: int) -> float:
    if sex == "male":
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

def bmi_target_range(age: int) -> Tuple[float, float]:
    upper = 24.9
    if age <= 49:
        lower = 18.5
    elif age <= 64:
        lower = 20.0
    else:
        lower = 21.5
    return (lower, upper)

def sex_label(sex: str) -> str:
    return "男性" if sex == "male" else "女性"

def activity_label(level: str) -> str:
    return {"low": "低い", "normal": "ふつう", "high": "高い"}.get(level, "ふつう")

def pal_from_activity(level: str) -> float:
    """
    概算の身体活動レベル（PAL）．
    まずは固定値で運用して，必要なら年齢帯や職種で細分化できます．
    """
    if level == "low":
        return 1.50
    if level == "high":
        return 2.00
    return 1.75  # normal

def bmi_value(height_cm: float, weight_kg: float) -> float:
    h_m = height_cm / 100.0
    return weight_kg / (h_m * h_m)

def compute_targets(
    height_cm: float,
    weight_kg: float,
    age: int,
    sex: str,
    activity_level: str,
) -> Dict[str, Any]:
    pal = pal_from_activity(activity_level)

    kcal_male = bmr_mifflin("male", height_cm, weight_kg, age) * pal
    kcal_female = bmr_mifflin("female", height_cm, weight_kg, age) * pal
    kcal = kcal_male if sex == "male" else kcal_female

    # 目標は概算（後で目的：減量/維持/増量を足すとより良い）
    protein_g = 0.83 * weight_kg
    fat_g_min = (kcal * 0.20) / 9
    fat_g_max = (kcal * 0.30) / 9
    satfat_g_max = (kcal * 0.07) / 9
    carb_g_min = (kcal * 0.50) / 4
    carb_g_max = (kcal * 0.65) / 4

    return {
        "sex": sex,
        "activity_level": activity_level,
        "pal": pal,
        "kcal": round(kcal),
        "kcal_male": round(kcal_male),
        "kcal_female": round(kcal_female),
        "kcal_diff": round(abs(kcal_male - kcal_female)),
        "protein_g": round(protein_g),
        "fat_g_range": (round(fat_g_min), round(fat_g_max)),
        "satfat_g_max": round(satfat_g_max),
        "carb_g_range": (round(carb_g_min), round(carb_g_max)),
        "bmi": round(bmi_value(height_cm, weight_kg), 1),
        "bmi_target": bmi_target_range(age),
    }

def build_menu_prompt(user: dict, t: dict) -> str:
    return f"""
あなたは管理栄養士の補助AIです．医療行為ではなく一般的な栄養提案として回答してください．
以下の目標にできるだけ沿う「日本の家庭料理」ベースの1日献立（朝・昼・夕・間食）を提案してください．

【利用者情報（自己申告）】
性別: {sex_label(t["sex"])}
身長: {user["height_cm"]} cm
体重: {user["weight_kg"]} kg
年齢: {user["age"]} 歳
活動量: {activity_label(t["activity_level"])}
BMI: {t["bmi"]}（目標BMI範囲: {t["bmi_target"][0]}〜{t["bmi_target"][1]}）

【本日の目標（概算）】
エネルギー: {t["kcal"]} kcal/日（PAL={t["pal"]}）
参考（同条件の推定）：男性 {t["kcal_male"]}，女性 {t["kcal_female"]}，差 {t["kcal_diff"]} kcal
たんぱく質: {t["protein_g"]} g/日
脂質: {t["fat_g_range"][0]}〜{t["fat_g_range"][1]} g/日（飽和脂肪酸 上限 {t["satfat_g_max"]} g/日）
炭水化物: {t["carb_g_range"][0]}〜{t["carb_g_range"][1]} g/日

【出力形式】
1) 今日の目標（kcal/PFC）を1行で
2) 朝・昼・夕・間食：料理名＋量の目安＋簡単な作り方（1〜2行）
3) 買い物リスト（食材）
4) 置き換え案（魚↔肉など）
5) 注意書き（持病や治療中は専門家へ等）．
句点は「．」を優先してください．
""".strip()

