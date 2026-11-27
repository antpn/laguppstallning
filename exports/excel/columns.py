from exports.utils import ColumnSpec

CALL_LIST_COLUMNS = [
    ColumnSpec(field='befattning', header='Befattning', width=20),
    ColumnSpec(field='namn', header='Namn', width=25),
    ColumnSpec(field='tel1', header='Tel', width=25),
    ColumnSpec(field='epost', header='Epost', width=50),
    ColumnSpec(field='adress', header='Adress', width=25),
    ColumnSpec(field='tel2', header='Alt. tel', width=25),
    ColumnSpec(field='arbete', header='Arbete', width=20),
]

PERSONNEL_COLUMNS = [
    ColumnSpec(field='namn', header='Namn', width=30),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=15),
    ColumnSpec(field='grad', header='Grad', width=15),
    ColumnSpec(field='grad_sedan', header='Sedan', width=10),
    ColumnSpec(field='befattning', header='Befattning', width=25),
    ColumnSpec(field=['befattnings_id', 'prio_befattning'], header='Befattning PRIO', width=35),
    ColumnSpec(field='i_befattning_sedan', header='Sedan', width=10),
]