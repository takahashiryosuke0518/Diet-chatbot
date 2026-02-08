from linebot.v3 import WebhookHandler
from linebot.v3.messaging import (
    Configuration, ApiClient, MessagingApi,
    ReplyMessageRequest, TextMessage,
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent

from .settings import CHANNEL_ACCESS_TOKEN, CHANNEL_SECRET
from .llm import generate_reply, generate_reply_from_messages
from .onboarding import (
    get_user_key, onboarding_reply, USER_STORE, Step,
    CMD_WEIGHT_RECORD, CMD_MENU_TODAY, CMD_EXERCISE_TODAY,
)
from .nutrition import compute_targets, build_menu_prompt, sex_label, activity_label
from .exercise import build_light_exercise_plan
from .topic_guard import tick_focus, set_focus, detect_topic_off, build_redirect_message

handler = WebhookHandler(CHANNEL_SECRET)
line_conf = Configuration(access_token=CHANNEL_ACCESS_TOKEN)

def reply(event: MessageEvent, text: str) -> None:
    with ApiClient(line_conf) as api_client:
        api = MessagingApi(api_client)
        api.reply_message_with_http_info(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[TextMessage(text=text)],
            )
        )

@handler.add(MessageEvent, message=TextMessageContent)
def on_text_message(event: MessageEvent):
    user_text = event.message.text.strip()
    user_id = get_user_key(event)

    # 1) オンボーディング／体重更新／活動量設定を最優先
    ob = onboarding_reply(user_id, user_text)
    if ob is not None:
        reply(event, ob)
        return

    # 2) 登録済み前提
    user = USER_STORE.get(user_id, {})
    if user.get("step") != Step.DONE:
        reply(event, "登録が完了していません．性別から順に入力してください．例：男性")
        return

    # 3) focusの残り回数を減らす（脱線検知はこの後）
    tick_focus(user)

    # 4) リッチメニューの文字列で分岐（完全一致）
    if user_text == CMD_MENU_TODAY:
        # 献立モードを開始
        set_focus(user, "diet", turns=6)

        h = float(user["height_cm"])
        w = float(user["weight_kg"])
        a = int(user["age"])
        sx = user.get("sex", "male")
        lvl = user.get("activity_level", "normal")

        t = compute_targets(h, w, a, sx, lvl)

        summary = (
            "今日の目標（概算）です．\n"
            f"性別：{sex_label(t['sex'])}\n"
            f"活動量：{activity_label(t['activity_level'])}（PAL={t['pal']}）\n"
            f"BMI：{t['bmi']}（目標範囲 {t['bmi_target'][0]}〜{t['bmi_target'][1]}）\n"
            f"エネルギー：{t['kcal']} kcal/日\n"
            f"参考：男性 {t['kcal_male']}，女性 {t['kcal_female']}，差 {t['kcal_diff']} kcal\n"
            f"たんぱく質：{t['protein_g']} g/日\n"
            f"脂質：{t['fat_g_range'][0]}〜{t['fat_g_range'][1]} g/日（飽和脂肪酸 上限 {t['satfat_g_max']} g/日）\n"
            f"炭水化物：{t['carb_g_range'][0]}〜{t['carb_g_range'][1]} g/日\n"
        )

        prompt = build_menu_prompt(user, t)
        menu = generate_reply_from_messages([{"role": "user", "content": prompt}])

        reply(event, summary + "\n" + menu)
        return

    if user_text == CMD_EXERCISE_TODAY:
        # 運動モードを開始
        set_focus(user, "exercise", turns=6)

        reply(event, build_light_exercise_plan(user))
        return

    # CMD_WEIGHT_RECORD は onboarding_reply 側で処理済み（DONEなら体重入力待ちに入る）．

    # 5) 脱線検知（直前が献立/運動モードのときだけ）
    if detect_topic_off(user, user_text):
        reply(event, build_redirect_message(user))
        return

    # 6) それ以外は通常応答（Gemma）
    reply(event, generate_reply(user_text))

