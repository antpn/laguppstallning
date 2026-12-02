from PySide6.QtCore import QObject, Signal


class DataEvents(QObject):
    grader_changed = Signal()
    omr_kassun_change = Signal()
    personal_changed = Signal()
    personal_kommentar_changed = Signal()
    personal_kompetens_changed = Signal()
    platser_kassun_changed = Signal()
    plutonsbefattningar_changed = Signal()
    plutonsbefattningar_personal_changed = Signal()
    priobefattningar_changed = Signal()
    underenheter_changed = Signal()
    plutonsbefattningar_type_changed = Signal()
    kompetenser_changed = Signal()

    def fire_all(self):
        for name, attr in vars(type(self)).items():
            if isinstance(attr, Signal):
                getattr(self, name).emit()