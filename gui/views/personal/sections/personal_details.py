from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QLineEdit, QGridLayout, QLabel, QComboBox, QHBoxLayout, QPushButton

from database.connection import Database
from database.crud import personal, grader, priobefattningar
from database.crud.kassunlista import get_position_list
from entities.person import Person
from gui.views.utils import clean_text


class PersonDetails(QWidget):
    person_updated = Signal(int)

    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        self._new: bool = False
        self.current_person_id: int | None = None
        self._vpn_kommentar: str | None = None # Storage for data that will not be edited
        self._vpn_inventerat: str | None = None # Storage for data that will not be edited

        # Skapa alla input-fält
        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.birth_date = QLineEdit()
        self.email = QLineEdit()
        self.phone1 = QLineEdit()
        self.phone2 = QLineEdit()
        self.address = QLineEdit()
        self.postal_code = QLineEdit()
        self.city = QLineEdit()
        self.grade = QComboBox()
        self.grade_since = QLineEdit()
        self.position = QComboBox()
        self.position_sice = QLineEdit()
        self.workplace = QLineEdit()

        self.vpn_nr = QLineEdit()
        self.rp_id = QLineEdit()
        self.vpn_lock = QLineEdit()
        self.kps_grg = QLineEdit()
        self.vpn_position = QComboBox()


        grid = QGridLayout()

        grid.addWidget(QLabel("Förnamn"), 0, 0, 1, 1)
        grid.addWidget(self.first_name, 0, 1, 1, 2)
        grid.addWidget(QLabel("Efternamn"), 0, 3, 1, 1)
        grid.addWidget(self.last_name, 0, 4, 1, 2)
        grid.addWidget(QLabel("Födelsedatum"), 0, 6, 1, 1)
        grid.addWidget(self.birth_date, 0, 7, 1, 2)

        grid.addWidget(QLabel("E-post"), 1, 0)
        grid.addWidget(self.email, 1, 1, 1, 3)
        grid.addWidget(QLabel("Telefon"), 1, 4, 1, 1)
        grid.addWidget(self.phone1, 1, 5, 1, 2)
        grid.addWidget(QLabel("Alt. telefon"), 1, 7, 1, 1)
        grid.addWidget(self.phone2, 1, 8, 1, 2)

        grid.addWidget(QLabel("Grad"), 2, 0, 1, 1)
        grid.addWidget(self.grade, 2, 1, 1, 1)
        grid.addWidget(QLabel("Sedan"), 2, 2, 1, 1)
        grid.addWidget(self.grade_since, 2, 3, 1, 1)
        grid.addWidget(QLabel("Adress"), 2, 4, 1, 1)
        grid.addWidget(self.address, 2, 5, 1, 5)

        grid.addWidget(QLabel("Befattning"), 3, 0, 1, 1)
        grid.addWidget(self.position, 3, 1, 1, 1)
        grid.addWidget(QLabel("Sedan"), 3, 2, 1, 1)
        grid.addWidget(self.position_sice, 3, 3, 1, 1)
        grid.addWidget(QLabel("Postnummer"), 3, 4, 1, 1)
        grid.addWidget(self.postal_code, 3, 5, 1, 1)
        grid.addWidget(QLabel("Postort"), 3, 6, 1, 1)
        grid.addWidget(self.city, 3, 7, 1, 3)

        grid.addWidget(QLabel("Arbetsplats"), 4, 4, 1, 1)
        grid.addWidget(self.workplace, 4, 5, 1, 5)

        grid.addWidget(QLabel("Vapennummer"), 0, 10, 1, 1)
        grid.addWidget(self.vpn_nr, 0, 11, 1, 1)
        grid.addWidget(QLabel("Rödpunkt ID"), 1, 10, 1, 1)
        grid.addWidget(self.rp_id, 1, 11, 1, 1)
        grid.addWidget(QLabel("Vapenlås ID"), 2, 10, 1, 1)
        grid.addWidget(self.vpn_lock, 2, 11, 1, 1)
        grid.addWidget(QLabel("Ksp/grg ID"), 3, 10, 1, 1)
        grid.addWidget(self.kps_grg, 3, 11, 1, 1)
        grid.addWidget(QLabel("Placering"), 4, 10, 1, 1)
        grid.addWidget(self.vpn_position, 4, 11, 1, 1)

        self.setLayout(grid)

        self.update_grader_list()
        self.update_befattning_list()
        self.update_vpn_position_list()


    def load_person(self, person_id: int | None):
        print("Loading person", person_id)
        self._new = False

        if person_id is None:
            self._clear_all()
            return
        person = personal.get_person(self._db, person_id)
        if person is None:
            self._clear_all()
            return

        self.current_person_id = person_id

        self.first_name.setText(person.fornamn or "")
        self.last_name.setText(person.efternamn or "")
        self.email.setText(person.epost or "")
        self.phone1.setText(person.tel1 or "")
        self.phone2.setText(person.tel2 or "")
        self.address.setText(person.adress or "")
        self.postal_code.setText(person.postnummer or "")
        self.city.setText(person.postort or "")

        self.first_name.setText(person.fornamn or "")
        self.last_name.setText(person.efternamn or "")
        self.birth_date.setText(person.fodelsedatum or "")
        self.email.setText(person.epost or "")
        self.phone1.setText(person.tel1 or "")
        self.phone2.setText(person.tel2 or "")
        self.address.setText(person.adress or "")
        self.postal_code.setText(person.postnummer or "")
        self.city.setText(person.postort or "")
        grade_index = self.grade.findData(person.grad)
        self.grade.setCurrentIndex(grade_index)
        self.grade_since.setText(str(person.grad_sedan) or "")
        position_index = self.position.findData(person.befattning_prio)
        self.position.setCurrentIndex(position_index)
        self.position_sice.setText(str(person.i_befattning_sedan) or "")
        self.workplace.setText(person.arbete or "")

        self.vpn_nr.setText(person.vpn_nr or "")
        self.rp_id.setText(person.vpn_rodpunkt or "")
        self.vpn_lock.setText(person.vpn_las or "")
        self.kps_grg.setText(person.ksp_grg or "")
        vpn_pos_index = self.vpn_position.findData(person.vpn_placering)
        self.vpn_position.setCurrentIndex(vpn_pos_index)

        self._vpn_kommentar = person.vpn_kommentar
        self._vpn_inventerat = person.vpn_inventerat

    def update_grader_list(self):
        self.grade.clear()
        self.grade.addItem("", None)
        for g in grader.get_select_list(db=self._db):
            self.grade.addItem(g.grad, g.id)


    def update_befattning_list(self):
        self.position.clear()
        self.position.addItem("", None)
        for p in priobefattningar.get_select_list(db=self._db):
            self.position.addItem(p.position, p.id)

    def update_vpn_position_list(self):
        self.vpn_position.clear()
        self.vpn_position.addItem("", None)
        for p in get_position_list(db=self._db):
            self.vpn_position.addItem(p.position, p.id)

    def new_person(self):
        self._new=True
        self._clear_all()

    def save_person(self):
        person = Person(
            id=self.current_person_id,
            fodelsedatum=clean_text(self.birth_date.text()),
            fornamn=clean_text(self.first_name.text()),
            efternamn=clean_text(self.last_name.text()),
            epost=clean_text(self.email.text()),
            tel1=clean_text(self.phone1.text()),
            tel2=clean_text(self.phone2.text()),
            adress=clean_text(self.address.text()),
            postnummer=clean_text(self.postal_code.text()),
            postort=clean_text(self.city.text()),
            arbete=clean_text(self.workplace.text()),
            grad=self.grade.currentData(),
            grad_sedan=clean_text(self.grade_since.text()),
            befattning_prio=self.position.currentData(),
            i_befattning_sedan=clean_text(self.position_sice.text()),
            vpn_placering=self.vpn_position.currentData(),
            vpn_nr=clean_text(self.vpn_nr.text()),
            vpn_rodpunkt=clean_text(self.rp_id.text()),
            vpn_las=clean_text(self.vpn_lock.text()),
            ksp_grg=clean_text(self.kps_grg.text()),
            vpn_kommentar=self._vpn_kommentar,
            vpn_inventerat=self._vpn_inventerat
        )

        if self._new:
            new_id = personal.insert(self._db, person)
            self.person_updated.emit(new_id)
        else:
            personal.update(self._db, person)
            self.person_updated.emit(self.current_person_id)

    def _clear_all(self):
        self.current_person_id = None
        self.first_name.clear()
        self.last_name.clear()
        self.birth_date.clear()
        self.email.clear()
        self.phone1.clear()
        self.phone2.clear()
        self.address.clear()
        self.postal_code.clear()
        self.city.clear()
        self.grade.clear()
        self.grade_since.clear()
        self.position.clear()
        self.position_sice.clear()
        self.workplace.clear()
        self.vpn_nr.clear()
        self.rp_id.clear()
        self.vpn_lock.clear()
        self.kps_grg.clear()
        self.vpn_position.clear()