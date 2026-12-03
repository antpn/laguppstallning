from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog, QWidget, QLineEdit, QComboBox, QGridLayout, QLabel, QVBoxLayout, QHBoxLayout, \
    QPushButton, QMessageBox, QSizePolicy

from database.connection import Database
from database.crud import personal, grader, priobefattningar, personal_kompetens, personal_kommentar, underenheter, \
    plutonsbefattningar_personal
from database.crud.platser_kassun import get_position_list
from entities.kommentar import PersonalKommentar
from entities.kompetenser import PersonalKompetenserView
from entities.person import Person, PersonTable
from gui.models.comments_person import CommentsPersonModel
from gui.models.kompetenser_person import KompetenserPersonModel
from gui.models.signals import DataEvents
from gui.views.modals.comment import CommentDialog
from gui.views.modals.competency import CompetencyDialog
from gui.views.utils import clean_text, BaseTable, ja_nej_msg_box, spara_avbryt_buttons


class PersonalDialog(QDialog):
    """
    Main dialog containing a detail edit view and a view containing two tables. One for competency and one for comments.
    """
    def __init__(self, db:Database, event_handler:DataEvents, person_id:int | None):
        super().__init__()

        self._db = db
        self._person_id = person_id

        # Varje sektion är sin egen widget – huvudfönstret ser bara dem
        self.section1 = PersonDetails(db, person_id, event_handler)
        self.section2 = PersonalRelations(db, person_id, event_handler)
        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()

        # Detaljvyn: ta bara den höjd innehållet behöver, väx inte
        self.section1.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        # Tabellen: låt den ta allt kvarvarande utrymme
        self.section2.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout()
        layout.addWidget(self.section1)
        layout.addWidget(self.section2)
        layout.addWidget(buttons)

        self.setLayout(layout)

        buttons.accepted.connect(self.accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

    def accept(self) -> None:
        """Saves the person and closes the dialog, if succeeded."""
        person_id = self.section1.save_person()
        if person_id is None:
            return  # Fail. The dialog remains opened
        self._person_id = person_id
        super().accept()

    def get_value(self) -> int | None:
        """
        Launches the dialog and waits for save.
        :return: The id for the edited or inserted person.
        """
        if self.exec():
            return self._person_id
        return None  # None = användaren avbröt


class PersonDetails(QWidget):

    def __init__(self, db: Database, person_id:int | None, event_handler:DataEvents):
        super().__init__()
        self._db = db
        self._event_handler = event_handler
        self.current_person_id = person_id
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
        self.platoon_position = QComboBox()

        self.vpn_nr = QLineEdit()
        self.rp_id = QLineEdit()
        self.vpn_lock = QLineEdit()
        self.kps_grg = QLineEdit()
        self.vpn_position = QComboBox()


        grid = QGridLayout()

        grid.addWidget(QLabel("Efternamn"), 0, 0, 1, 1)
        grid.addWidget(self.last_name, 0, 1, 1, 1)
        grid.addWidget(QLabel("Förnamn"), 0, 2, 1, 1)
        grid.addWidget(self.first_name, 0, 3, 1, 1)
        grid.addWidget(QLabel("Födelsedatum"), 0, 4, 1, 1)
        grid.addWidget(self.birth_date, 0, 5, 1, 2)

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

        grid.addWidget(QLabel("Befattning PRIO"), 3, 0, 1, 1)
        grid.addWidget(self.position, 3, 1, 1, 1)
        grid.addWidget(QLabel("Sedan"), 3, 2, 1, 1)
        grid.addWidget(self.position_sice, 3, 3, 1, 1)
        grid.addWidget(QLabel("Postnummer"), 3, 4, 1, 1)
        grid.addWidget(self.postal_code, 3, 5, 1, 1)
        grid.addWidget(QLabel("Postort"), 3, 6, 1, 1)
        grid.addWidget(self.city, 3, 7, 1, 3)

        grid.addWidget(QLabel('Befattning pluton'), 4,0,1,1)
        grid.addWidget(self.platoon_position, 4,1,1,1)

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
        self.update_platoon_position_list()
        self.update_vpn_position_list()

        self._event_handler.personal_changed.connect(self.load_person)
        self._event_handler.priobefattningar_changed.connect(self.update_befattning_list)
        self._event_handler.platser_kassun_changed.connect(self.update_vpn_position_list)

        self.load_person()


    def load_person(self):
        print("Loading person", self.current_person_id)
        person_id = self.current_person_id

        if person_id is None:
            self._clear_all()
            return

        person = personal.get_person(self._db, person_id)
        if person is None:
            self._clear_all()
            return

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
        self.grade_since.setText(str(person.grad_sedan) if person.grad_sedan is not None else "")
        position_index = self.position.findData(person.befattning_prio)
        self.position.setCurrentIndex(position_index)
        self.position_sice.setText(str(person.i_befattning_sedan) if person.i_befattning_sedan is not None else "")
        self.workplace.setText(person.arbete or "")

        platoon_position_idx = self.platoon_position.findData(person.befattning_plut_id)
        self.platoon_position.setCurrentIndex(platoon_position_idx)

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

    def update_platoon_position_list(self):
        self.platoon_position.clear()
        self.platoon_position.addItem("", None)
        for b in plutonsbefattningar_personal.select_unit_position(self._db):
            self.platoon_position.addItem(b.item, b.id)


    def save_person(self) -> int | None:
        person = PersonTable(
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

        prio_ok = self._check_prio_duplicate(person)

        if not prio_ok:
            _continue = ja_nej_msg_box(parent=self, title="För måna personer i befattning",
                                       message="Det finns redan en person med denna PRIO-befattning. \n"
                                               "Om du fortsätter kommer den personen att tappa sin befattning. \n"
                                               "Vill du fortsätta?",
                                       icon=QMessageBox.Icon.Warning)
            if not _continue:
                return
            else:
                personal.clear_prio_position(self._db, person.befattning_prio)

        if self.current_person_id is None:
            return_id = personal.insert(self._db, person)
        else:
            personal.update(self._db, person)
            return_id = self.current_person_id

        self._event_handler.personal_changed.emit()
        return return_id

    def _check_prio_duplicate(self, person:PersonTable) -> bool:
        """
        Check if the person is savable or if the PRIO id already is taken and that only one is allowed.
        :param person: The person data to check
        :return: If the person is savable.
        """
        if person.befattning_prio is None:
            return True

        prio_data = priobefattningar.select_priobefattning(self._db, person.befattning_prio)

        if prio_data is None or prio_data.flera_ok == 1:
            return True

        persons_with_position = personal.select_persons_in_prio_position(self._db, person.befattning_prio)

        n_persons = 0
        for p in persons_with_position:
            if not p.id == person.id:
                n_persons += 1

        if n_persons > 0:
            return False
        else:
            return True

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


class PersonalRelations(QWidget):
    def __init__(self, db: Database, person_id: int | None, event_handler:DataEvents):
        super().__init__()
        self._db = db
        self._event_handler = event_handler
        self._current_person_id = person_id
        self.comp_model = KompetenserPersonModel(self._db, self._event_handler, person_id)
        self.comment_model = CommentsPersonModel(self._db, self._event_handler, person_id)

        # --- Left: Competency ---
        comp_column = QVBoxLayout()
        comp_column.addWidget(QLabel("Kompetenser"))

        self.comp_table = BaseTable(self.comp_model)
        comp_column.addWidget(self.comp_table)

        comp_buttons = QHBoxLayout()
        self.btn_comp_add = QPushButton("Lägg till")
        self.btn_comp_edit = QPushButton("Redigera")
        self.btn_comp_delete = QPushButton("Ta bort")
        comp_buttons.addWidget(self.btn_comp_add)
        comp_buttons.addWidget(self.btn_comp_edit)
        comp_buttons.addWidget(self.btn_comp_delete)
        comp_column.addLayout(comp_buttons)

        self.btn_comp_add.clicked.connect(self.add_competency)
        self.btn_comp_edit.clicked.connect(self.edit_competency)
        self.btn_comp_delete.clicked.connect(self.delete_competency)

        # --- Right: Comments ---
        comment_column = QVBoxLayout()
        comment_column.addWidget(QLabel("Kommentarer"))

        self.comment_table = BaseTable(self.comment_model)
        comment_column.addWidget(self.comment_table)

        comment_buttons = QHBoxLayout()
        self.btn_comment_add = QPushButton("Lägg till")
        self.btn_comment_edit = QPushButton("Redigera")
        self.btn_comment_delete = QPushButton("Ta bort")
        comment_buttons.addWidget(self.btn_comment_add)
        comment_buttons.addWidget(self.btn_comment_edit)
        comment_buttons.addWidget(self.btn_comment_delete)
        comment_column.addLayout(comment_buttons)

        # Connect comment buttons
        self.btn_comment_add.clicked.connect(self.add_comment)
        self.btn_comment_edit.clicked.connect(self.edit_comment)
        self.btn_comment_delete.clicked.connect(self.delete_comment)

        # --- Place the columns side by side ---
        layout = QHBoxLayout()
        layout.addLayout(comp_column)
        layout.addLayout(comment_column)
        self.setLayout(layout)

        self.comp_model.refresh()
        self.comment_model.refresh()


    def _selected_comp(self) -> PersonalKompetenserView:
        return self.comp_table.selected_object()

    def _selected_comment(self) -> PersonalKommentar:
        return self.comment_table.selected_object()

    def add_competency(self):
        new_comp = PersonalKompetenserView(
            personal_id=self._current_person_id
        )
        dialog=CompetencyDialog(self._db, new_comp, self._event_handler, parent=self)
        dialog.exec()

    def edit_competency(self):
        selected_comp = self._selected_comp()
        if selected_comp is None:
            return
        dialog=CompetencyDialog(self._db, selected_comp, self._event_handler)
        dialog.exec()

    def delete_competency(self):
        selected_comp = self._selected_comp()  # markerad kompetens (från BaseTable)
        if selected_comp is None:
            return  # inget valt, gör inget

        msg_check_ok = ja_nej_msg_box(parent=self,
                                   title="Ta bort kompetens?",
                                   message=f"Vill du ta bort kompetensen '{selected_comp.kompetens}'?\n"
                                           f"Åtgärden kan inte ångras.",
                                   icon=QMessageBox.Icon.Warning,
                                   default=False)

        if msg_check_ok:
            personal_kompetens.personal_kompentens_delete(self._db, selected_comp)
            self._event_handler.personal_kompetens_changed.emit()

    def add_comment(self):
        new_comment = PersonalKommentar(personal_id=self._current_person_id)
        dialog = CommentDialog(self._db, new_comment, self._event_handler)
        dialog.exec()

    def edit_comment(self):
        selected_comment = self._selected_comment()
        if selected_comment is None:
            return
        dialog = CommentDialog(self._db, selected_comment, self._event_handler)
        dialog.exec()


    def delete_comment(self):
        selected_comment = self._selected_comment()
        if selected_comment is None:
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort kommentar?",
                                      message=f"Vill du ta bort kommentaren?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)

        if msg_check_ok:
            personal_kommentar.delete_comment(self._db, selected_comment)
            self._event_handler.personal_kommentar_changed.emit()
