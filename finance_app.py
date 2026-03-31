import sys
import json
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem, QLabel,
    QComboBox, QMessageBox, QTabWidget, QHeaderView, QDoubleSpinBox
)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtChart import QChart, QChartView, QLineSeries, QDateTimeAxis, QValueAxis
from PyQt5.QtCore import QDateTime as QDT


SAVE_FILE = "finance.json"

CATEGORIES_INCOME = ["Зарплата", "Фриланс", "Подарок", "Другое"]
CATEGORIES_EXPENSE = ["Еда", "Транспорт", "ЖКХ", "Развлечения", "Здоровье", "Одежда", "Другое"]


def load_records():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_records(records):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Менеджер финансов")
        self.setMinimumSize(800, 600)
        self.records = load_records()
        self.init_ui()
        self.refresh_table()
        self.refresh_balance()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)

        # заголовок и баланс
        title = QLabel("Менеджер финансов")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.balance_label = QLabel("Баланс: 0.00 руб.")
        self.balance_label.setFont(QFont("Arial", 13))
        self.balance_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.balance_label)

        # вкладки
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # вкладка добавления
        add_tab = QWidget()
        add_layout = QVBoxLayout(add_tab)

        type_layout = QHBoxLayout()
        type_label = QLabel("Тип:")
        type_layout.addWidget(type_label)
        self.type_box = QComboBox()
        self.type_box.addItems(["Доход", "Расход"])
        self.type_box.currentIndexChanged.connect(self.on_type_changed)
        self.type_box.setFixedWidth(120)
        type_layout.addWidget(self.type_box)
        type_layout.addStretch()
        add_layout.addLayout(type_layout)

        cat_layout = QHBoxLayout()
        cat_label = QLabel("Категория:")
        cat_layout.addWidget(cat_label)
        self.category_box = QComboBox()
        self.category_box.addItems(CATEGORIES_INCOME)
        self.category_box.setFixedWidth(180)
        cat_layout.addWidget(self.category_box)
        cat_layout.addStretch()
        add_layout.addLayout(cat_layout)

        sum_layout = QHBoxLayout()
        sum_label = QLabel("Сумма (руб.):")
        sum_layout.addWidget(sum_label)
        self.sum_input = QDoubleSpinBox()
        self.sum_input.setRange(0.01, 9999999.99)
        self.sum_input.setDecimals(2)
        self.sum_input.setValue(0.00)
        self.sum_input.setFixedWidth(180)
        sum_layout.addWidget(self.sum_input)
        sum_layout.addStretch()
        add_layout.addLayout(sum_layout)

        desc_layout = QHBoxLayout()
        desc_label = QLabel("Описание:")
        desc_layout.addWidget(desc_label)
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Необязательно...")
        desc_layout.addWidget(self.desc_input)
        add_layout.addLayout(desc_layout)

        add_btn = QPushButton("Добавить запись")
        add_btn.setMinimumHeight(35)
        add_btn.clicked.connect(self.add_record)
        add_layout.addWidget(add_btn)
        add_layout.addStretch()
        tabs.addTab(add_tab, "Добавить")

        # вкладка истории
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Дата", "Тип", "Категория", "Сумма", "Описание"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        history_layout.addWidget(self.table)

        del_btn = QPushButton("Удалить выбранную запись")
        del_btn.clicked.connect(self.delete_record)
        history_layout.addWidget(del_btn)
        tabs.addTab(history_tab, "История")

        # вкладка графика
        chart_tab = QWidget()
        chart_layout = QVBoxLayout(chart_tab)

        self.chart_view = QChartView()
        chart_layout.addWidget(self.chart_view)

        refresh_chart_btn = QPushButton("Обновить график")
        refresh_chart_btn.clicked.connect(self.refresh_chart)
        chart_layout.addWidget(refresh_chart_btn)
        tabs.addTab(chart_tab, "График баланса")

        tabs.currentChanged.connect(lambda idx: self.refresh_chart() if idx == 2 else None)

    def on_type_changed(self):
        self.category_box.clear()
        if self.type_box.currentText() == "Доход":
            self.category_box.addItems(CATEGORIES_INCOME)
        else:
            self.category_box.addItems(CATEGORIES_EXPENSE)

    def add_record(self):
        amount = self.sum_input.value()
        if amount <= 0:
            QMessageBox.warning(self, "Ошибка", "Введите сумму больше нуля")
            return
        record = {
            "date": QDateTime.currentDateTime().toString("dd.MM.yyyy HH:mm"),
            "type": self.type_box.currentText(),
            "category": self.category_box.currentText(),
            "amount": amount,
            "desc": self.desc_input.text().strip()
        }
        self.records.append(record)
        save_records(self.records)
        self.desc_input.clear()
        self.sum_input.setValue(0.00)
        self.refresh_table()
        self.refresh_balance()
        QMessageBox.information(self, "Готово", "Запись добавлена")

    def refresh_table(self):
        self.table.setRowCount(0)
        for r in self.records:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(r["date"]))
            type_item = QTableWidgetItem(r["type"])
            if r["type"] == "Доход":
                type_item.setForeground(QColor("#27ae60"))
            else:
                type_item.setForeground(QColor("#e74c3c"))
            self.table.setItem(row, 1, type_item)
            self.table.setItem(row, 2, QTableWidgetItem(r["category"]))
            amount_item = QTableWidgetItem(f"{r['amount']:.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 3, amount_item)
            self.table.setItem(row, 4, QTableWidgetItem(r.get("desc", "")))

    def refresh_balance(self):
        income = sum(r["amount"] for r in self.records if r["type"] == "Доход")
        expense = sum(r["amount"] for r in self.records if r["type"] == "Расход")
        balance = income - expense
        color = "#27ae60" if balance >= 0 else "#e74c3c"
        self.balance_label.setText(f"Баланс: {balance:.2f} руб.  |  Доходы: {income:.2f}  |  Расходы: {expense:.2f}")
        self.balance_label.setStyleSheet(f"color: {color};")

    def delete_record(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите запись для удаления")
            return
        reply = QMessageBox.question(self, "Удаление", "Удалить эту запись?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.records.pop(row)
            save_records(self.records)
            self.refresh_table()
            self.refresh_balance()

    def refresh_chart(self):
        if not self.records:
            return

        series = QLineSeries()
        series.setName("Баланс")

        balance = 0.0
        for r in self.records:
            if r["type"] == "Доход":
                balance += r["amount"]
            else:
                balance -= r["amount"]
            dt = QDT.fromString(r["date"], "dd.MM.yyyy HH:mm")
            series.append(dt.toMSecsSinceEpoch(), balance)

        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Изменение баланса")
        chart.legend().setVisible(True)

        axis_x = QDateTimeAxis()
        axis_x.setFormat("dd.MM")
        axis_x.setTitleText("Дата")
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setTitleText("Баланс (руб.)")
        chart.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)

        self.chart_view.setChart(chart)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
