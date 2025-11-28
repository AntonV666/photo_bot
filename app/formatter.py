from typing import Any, Dict, List
import html


def _esc(value: Any) -> str:
    if value is None:
        return ""
    return html.escape(str(value))


def _format_shade(shade: Dict[str, Any]) -> str:
    code = _esc(shade.get("code") or "—")
    label = _esc(shade.get("label") or "—")
    finish = _esc(shade.get("finish") or "—")
    return f"<code>{code}</code> — <b>{label}</b> ({finish})"


def format_result_for_user(result: Dict[str, Any]) -> str:
    """
    Принимает JSON из модели и готовит HTML-ответ для пользователя.
    Используем parse_mode='HTML', переносы строк — через \n.
    """
    status = result.get("status", "unknown")

    # ===== ПЛОХОЕ ФОТО =====
    if status == "bad_photo":
        warnings: List[str] = result.get("warnings", []) or []
        explanation = _esc(result.get("explanation") or "")

        if warnings:
            warnings_text = "\n".join(f"• {_esc(w)}" for w in warnings)
        else:
            warnings_text = "Причина не указана."

        return (
            "😔 По этому фото не получается корректно подобрать оттенки.\n\n"
            f"<b>Почему:</b>\n{warnings_text}\n\n"
            f"<b>Как сделать новое фото:</b>\n{explanation}"
        )

    # ===== НЕОЖИДАННЫЙ СТАТУС =====
    if status != "ok":
        return "⚠️ Не удалось обработать фото. Попробуйте ещё раз позже."

    # ===== НОРМАЛЬНЫЙ СЛУЧАЙ =====
    main_shade = result.get("main_shade")
    alternatives: List[Dict[str, Any]] = result.get("alternatives") or []
    per_zone = result.get("per_zone") or {}
    warnings: List[str] = result.get("warnings") or []
    explanation = result.get("explanation") or ""

    lines: List[str] = []

    lines.append("✨ Я подобрала для вас варианты минеральной основы:")

    # 1. Основной оттенок
    lines.append("\n\n<b>1. Основной оттенок</b>")
    if main_shade:
        lines.append(_format_shade(main_shade))
    else:
        lines.append("<i>не определён</i>")

    # 2. Альтернативы (до двух)
    lines.append("\n\n<b>2. Альтернативы</b>")
    if alternatives:
        for alt in alternatives[:2]:
            relation = alt.get("relation")
            shade_line = _format_shade(alt)
            if relation:
                shade_line += f" — <i>{_esc(relation)}</i>"
            lines.append(f"• {shade_line}")
    else:
        lines.append("<i>не предложены</i>")

    # 3. Рекомендации по зонам
    face = per_zone.get("face")
    neck = per_zone.get("neck")
    if face or neck:
        lines.append("\n\n<b>3. Рекомендации по зонам</b>")
        if face:
            face_code = _esc(face.get("code", "—"))
            face_reason = _esc(face.get("reason", ""))
            lines.append(f"• Лицо: <code>{face_code}</code> — {face_reason}")
        if neck:
            neck_code = _esc(neck.get("code", "—"))
            neck_reason = _esc(neck.get("reason", ""))
            lines.append(f"• Шея: <code>{neck_code}</code> — {neck_reason}")

    # 4. Предупреждения
    if warnings:
        lines.append("\n\n<b>4. Предупреждения</b>")
        for w in warnings:
            lines.append(f"• {_esc(w)}")

    # 5. Комментарий визажиста
    if explanation:
        lines.append("\n\n<b>5. Комментарий визажиста</b>")
        lines.append(_esc(explanation))

    lines.append("\n\nЕсли хотите, можете прислать другое фото — я подберу ещё варианты. 💄")

    return "\n".join(lines)


