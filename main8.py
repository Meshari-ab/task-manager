import sys
from PyQt5.QtWidgets import (QApplication, QWidget, QPushButton, QLineEdit, QListWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QListWidgetItem, QAbstractItemView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtGui import QColor
import json

class TaskManager(QWidget):
    def __init__(self):
        super().__init__()
        self.task_input = QLineEdit(self)
        self.list_widget = QListWidget(self)
        self.add_button = QPushButton("Add", self)
        self.delete_button = QPushButton("Delete", self)
        self.done_button = QPushButton("Done", self)
        self.clabel = QLabel("Total tasks: 0 | Completed tasks: 0 | Remaining tasks: 0",self)

        self.list_widget.setDragDropMode(QAbstractItemView.InternalMove)
        self.list_widget.setDefaultDropAction(Qt.MoveAction)
        self.list_widget.setDragEnabled(True)
        self.list_widget.setAcceptDrops(True)
        self.list_widget.setDropIndicatorShown(True)

        self.load_tasks()

        self.initUI()

    def initUI(self):
        self.setWindowTitle("Task Manager")

        vbox = QVBoxLayout()
        vbox.addWidget(self.clabel)
        vbox.addWidget(self.task_input)
        vbox.addWidget(self.list_widget)
        self.setLayout(vbox)
        self.task_input.setAlignment(Qt.AlignCenter)
        hbox = QHBoxLayout()
        hbox.addWidget(self.add_button)
        hbox.addWidget(self.delete_button)
        hbox.addWidget(self.done_button)
        vbox.addLayout(hbox)

        self.task_input.setObjectName("task_input")
        self.list_widget.setObjectName("list_widget")
        self.add_button.setObjectName("add")
        self.delete_button.setObjectName("delete")
        self.done_button.setObjectName("done")

        self.setStyleSheet("""
        QPushButton, QLineEdit, QListWidget, QLabel {font-family: calibri; font-weight: bold;}
        QPushButton {font-size: 40px; padding: 7px 15px; margin: 2px;}
        QLineEdit {font-size: 25px;}
        QListWidget {font-size: 30px;}
        QLabel {font-size: 20px;}
        """)

        self.task_input.setPlaceholderText("Enter the task")

        self.add_button.clicked.connect(self.add)
        self.delete_button.clicked.connect(self.delete)
        self.done_button.clicked.connect(self.done)

    def update_count(self):
        total = self.list_widget.count()
        done = 0
        for i in range(total):
            item = self.list_widget.item(i)
            if item.font().strikeOut():
                done += 1
        remaining = total - done
        self.clabel.setText(f"Total tasks: {total} | Completed tasks: {done} | Remaining tasks: {remaining}")

    def add(self):
        task = self.task_input.text()
        if task != "":
            item = QListWidgetItem(task)
            item.setFlags(item.flags() | Qt.ItemIsEditable)
            self.list_widget.addItem(item)
            self.update_count()
        self.task_input.clear()

    def delete(self):
        self.list_widget.takeItem(self.list_widget.currentRow())
        self.update_count()

    def done(self):
        current = self.list_widget.currentItem()
        if current is not None:
            font = current.font()
            current_state = font.strikeOut()
            font.setStrikeOut(not current_state)
            current.setFont(font)
            if font.strikeOut():
                current.setBackground(QColor ("gray"))
            else:
                current.setBackground(QColor("white"))
            self.update_count()
            self.sort_tasks()

    def sort_tasks(self):
        undone = []
        done = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            data = {
                "text": item.text(),
                "strike": item.font().strikeOut(),
                "background": item.background()
            }
            if data["strike"]:
                done.append(data)
            else:
                undone.append(data)
        self.list_widget.clear()
        for data in undone + done:
            new_item = QListWidgetItem(data["text"])
            font = new_item.font()
            font.setStrikeOut(data["strike"])
            new_item.setFont(font)
            new_item.setBackground(data["background"])
            new_item.setFlags(new_item.flags() | Qt.ItemIsEditable)
            self.list_widget.addItem(new_item)


    def save_tasks(self):
        tasks = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            task_data = {
                "text": item.text(),
                "done": item.font().strikeOut()}
            tasks.append(task_data)
        with open("tasks.json", "w", encoding="utf-8") as file:
            json.dump(tasks, file, ensure_ascii=False, indent=4)

    def load_tasks(self):
        try:
            with open("tasks.json", "r", encoding="utf-8") as file:
                tasks = json.load(file)
            for task in tasks:
                item = QListWidgetItem(task["text"])
                font = item.font()
                font.setStrikeOut(task["done"])
                if task["done"]:
                    item.setBackground(QColor("gray"))
                else:
                    item.setBackground(QColor("white"))
                item.setFont(font)
                item.setFlags(item.flags() | Qt.ItemIsEditable)
                self.list_widget.addItem(item)
        except FileNotFoundError:
            pass

    def closeEvent(self, event):
        self.save_tasks()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    task = TaskManager()
    task.show()
    sys.exit(app.exec_())