from datetime import datetime
from docx import Document
from docx.shared import Pt


def export_shopping_list_txt(path, meds):
    lines = [
        "СПИСОК ПОКУПОК ДЛЯ ДОМАШНЕЙ АПТЕЧКИ",
        f"Сформировано: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
        "-" * 52,
        "",
    ]
    if not meds:
        lines.append("Все лекарства в норме — просроченных или истекающих позиций нет.")
    else:
        for i, m in enumerate(meds, 1):
            lines.append(f"{i}. {m['name']} ({m['category']}) — годен до {m['expiry_date']} [{m['quantity']}]")
            if m["notes"]:
                lines.append(f"   Примечание: {m['notes']}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def generate_metrics_report_docx(path, profile_name, metric_label, rows):
    doc = Document()
    doc.add_heading(f"Дневник показателей: {metric_label}", level=1)
    doc.add_paragraph(f"Пациент (профиль): {profile_name}")
    doc.add_paragraph(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}")

    if not rows:
        doc.add_paragraph("Нет замеров за выбранный период.")
    else:
        table = doc.add_table(rows=1, cols=3)
        hdr = table.rows[0].cells
        hdr[0].text = "Дата и время"
        hdr[1].text = "Значение"
        hdr[2].text = "Примечание"
        for r in rows:
            cells = table.add_row().cells
            cells[0].text = str(r["measured_at"])
            if r["metric_type"] == "bp":
                cells[1].text = f"{int(r['val1'])}/{int(r['val2'])} мм рт. ст. (пульс {int(r['val3'])})"
            elif r["metric_type"] == "sugar":
                cells[1].text = f"{r['val1']:.1f} ммоль/л"
            else:
                cells[1].text = f"{r['val1']:.1f} кг"
            cells[2].text = str(r["note"] or "")

    doc.save(path)


def generate_symptoms_report_docx(path, profile_name, period_label, rows):
    doc = Document()
    doc.add_heading("Дневник симптомов и самочувствия", level=1)
    doc.add_paragraph(f"Пациент (профиль): {profile_name}")
    doc.add_paragraph(f"Период: {period_label}")
    doc.add_paragraph(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}")

    if not rows:
        doc.add_paragraph("За выбранный период записей нет.")
    else:
        table = doc.add_table(rows=1, cols=6)
        hdr = table.rows[0].cells
        hdr[0].text = "Дата и время"
        hdr[1].text = "Темп."
        hdr[2].text = "Симптом"
        hdr[3].text = "Сила"
        hdr[4].text = "Сон / Настроение"
        hdr[5].text = "Комментарий"
        for r in rows:
            cells = table.add_row().cells
            cells[0].text = str(r["recorded_at"])
            cells[1].text = f"{r['temperature']:.1f} °C"
            cells[2].text = str(r["symptom"])
            cells[3].text = f"{r['severity']}/5"
            cells[4].text = f"{r['sleep_hours']:.1f} ч • {r['mood']}"
            cells[5].text = str(r["note"] or "")

    doc.save(path)


def generate_doctor_summary_docx(path, profile_name, metrics_rows, courses_rows, symptoms_rows):
    doc = Document()
    title = doc.add_heading("Сводка состояния здоровья для врача", level=1)
    for run in title.runs:
        run.font.size = Pt(18)

    doc.add_paragraph(f"Пациент (профиль): {profile_name}")
    doc.add_paragraph(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    doc.add_paragraph("Сформировано локально в программе «Мед.Навигатор — Домашняя медицинская станция».")

    doc.add_heading("1. Текущие курсы приёма лекарств", level=2)
    if not courses_rows:
        doc.add_paragraph("Активных курсов нет.")
    else:
        t = doc.add_table(rows=1, cols=4)
        h = t.rows[0].cells
        h[0].text = "Препарат"
        h[1].text = "Дозировка"
        h[2].text = "Прогресс"
        h[3].text = "Примечание"
        for c in courses_rows:
            row = t.add_row().cells
            row[0].text = c["name"]
            row[1].text = f"{c['dosage']} ({c['times_per_day']} р./день)"
            row[2].text = f"{c['days_done']} из {c['days_total']} дн."
            row[3].text = c["notes"] or ""

    doc.add_heading("2. Дневник симптомов и самочувствия", level=2)
    if not symptoms_rows:
        doc.add_paragraph("Записей о симптомах нет.")
    else:
        t = doc.add_table(rows=1, cols=5)
        h = t.rows[0].cells
        h[0].text = "Дата"
        h[1].text = "Темп."
        h[2].text = "Симптом"
        h[3].text = "Сила (1–5)"
        h[4].text = "Комментарий"
        for s in symptoms_rows:
            row = t.add_row().cells
            row[0].text = s["recorded_at"]
            row[1].text = f"{s['temperature']:.1f} °C"
            row[2].text = s["symptom"]
            row[3].text = str(s["severity"])
            row[4].text = s["note"] or ""

    doc.add_heading("3. Последние показатели (давление, сахар, вес)", level=2)
    if not metrics_rows:
        doc.add_paragraph("Замеров нет.")
    else:
        t = doc.add_table(rows=1, cols=4)
        h = t.rows[0].cells
        h[0].text = "Дата"
        h[1].text = "Тип"
        h[2].text = "Значение"
        h[3].text = "Примечание"
        labels = {"bp": "Давление", "sugar": "Сахар", "weight": "Вес"}
        for r in metrics_rows:
            row = t.add_row().cells
            row[0].text = r["measured_at"]
            row[1].text = labels.get(r["metric_type"], r["metric_type"])
            if r["metric_type"] == "bp":
                row[2].text = f"{int(r['val1'])}/{int(r['val2'])} (пульс {int(r['val3'])})"
            elif r["metric_type"] == "sugar":
                row[2].text = f"{r['val1']:.1f} ммоль/л"
            else:
                row[2].text = f"{r['val1']:.1f} кг"
            row[3].text = r["note"] or ""

    doc.save(path)


def generate_emergency_docx(path, title, signs, actions, docs_list):
    doc = Document()
    doc.add_heading(f"Экстренная памятка: {title}", level=1)
    doc.add_paragraph("Экстренные номера: 103 (Скорая помощь), 112 (Единая служба спасения)")

    doc.add_heading("Признаки для немедленного вызова скорой", level=2)
    for s in signs:
        doc.add_paragraph(s, style="List Bullet")

    doc.add_heading("Что делать до приезда врача", level=2)
    for a in actions:
        doc.add_paragraph(a, style="List Bullet")

    doc.add_heading("Какие документы взять с собой", level=2)
    for d in docs_list:
        doc.add_paragraph(d, style="List Bullet")

    doc.save(path)
