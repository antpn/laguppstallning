from dataclasses import dataclass

from reportlab.lib.units import mm


@dataclass(frozen=True)
class ColumnSpec:
    field: str | list[str]
    header: str
    width: float
    truncate: bool = True
    separator = ' '


WEAPONS_COLUMNS = [
    ColumnSpec(field='placering', header='Plac.', width=10 * mm),
    ColumnSpec(field='namn', header='Namn', width=40 * mm),
    ColumnSpec(field='vpn_nr', header='Vapennr', width=20 * mm, truncate=False),
    ColumnSpec(field='vpn_rodpunkt', header='RP+OR', width=30 * mm, truncate=False),
    ColumnSpec(field='vpn_las', header='Vapenlås', width=20 * mm, truncate=False),
    ColumnSpec(field='ksp_grg', header='Ksp/grg', width=15 * mm, truncate=False),
    ColumnSpec(field='vpn_kommentar', header='Kommentar', width=30 * mm),
    ColumnSpec(field='vpn_inventerat', header='Inventerat', width=25 * mm, truncate=False),
]

CALL_LIST_COLUMNS = [
    ColumnSpec(field='befattning', header='Befattning', width=20 * mm),
    ColumnSpec(field='namn', header='Namn', width=25 * mm),
    ColumnSpec(field='tel1', header='Tel', width=25 * mm),
    ColumnSpec(field='epost', header='Epost', width=50 * mm, truncate=False),
    ColumnSpec(field='adress', header='Adress', width=25 * mm),
    ColumnSpec(field='tel2', header='Alt. tel', width=25 * mm),
    ColumnSpec(field='arbete', header='Arbete', width=20 * mm),
]

PERSONNEL_COLUMNS = [
    ColumnSpec(field='namn', header='Namn', width=30 * mm),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=25 * mm),
    ColumnSpec(field='grad', header='Grad', width=25 * mm),
    ColumnSpec(field='grad_sedan', header='Sedan', width=25 * mm),
    ColumnSpec(field='befattning', header='Befattning', width=25 * mm),
    ColumnSpec(field=['befattnings_id', 'prio_befattning'], header='Befattning PRIO', width=35 * mm),
    ColumnSpec(field='i_befattning_sedan', header='Sedan', width=25 * mm),
]

PERSONNEL_WEAPONS = [
    ColumnSpec(field='namn', header='Namn', width=30 * mm),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=20 * mm),
    ColumnSpec(field='vpn_nr', header='Vapennr', width=20 * mm, truncate=False),
    ColumnSpec(field='vpn_rodpunkt', header='RP+OR', width=30 * mm, truncate=False),
    ColumnSpec(field='vpn_las', header='Vapenlås', width=20 * mm, truncate=False),
    ColumnSpec(field='ksp_grg', header='Ksp/grg', width=15 * mm, truncate=False),
    ColumnSpec(field='vpn_kommentar', header='Kommentar', width=30 * mm),
    ColumnSpec(field='vpn_inventerat', header='Inventerat', width=25 * mm, truncate=False),
]

PRIO_COLUMNS = [
    ColumnSpec(field='befattnings_id', header='PRIO ID', width=20 * mm),
    ColumnSpec(field='prio_befattning', header='Befattning PRIO', width=35 * mm),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=20 * mm),
    ColumnSpec(field='namn', header='Namn', width=30 * mm),
    ColumnSpec(field='i_befattning_sedan', header='PRIO-befattning sedan', width=25 * mm),
    ColumnSpec(field='befattning', header='Befattning', width=25 * mm)
]

PLATOON_COLUMNS = [
    ColumnSpec(field='befattning', header='Befattning', width=25 * mm),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=20 * mm),
    ColumnSpec(field='namn', header='Namn', width=30 * mm),
    ColumnSpec(field='grad', header='Grad', width=25 * mm),
    ColumnSpec(field='grad_sedan', header='Sedan', width=25 * mm),
    ColumnSpec(field=['befattnings_id', 'prio_befattning'], header='Befattning PRIO', width=35 * mm),
    ColumnSpec(field='i_befattning_sedan', header='Sedan', width=25 * mm),
]

COLLECTION_COLUMNS = [
    ColumnSpec(field='enhet', header='Enhet', width=12 * mm),
    ColumnSpec(field='antal', header='Antal', width=9 * mm),
    ColumnSpec(field='n_pc', header='Plutonchefer (2)', width=25 * mm),
    ColumnSpec(field='n_sig', header='Signalister (2)', width=22 * mm),
    ColumnSpec(field='n_dog', header='Hundförare (2)', width=22 * mm),
    ColumnSpec(field='n_gc', header='Gruppchefer (8)', width=20 * mm),
    ColumnSpec(field='n_sold', header='Soldater (16)', width=25 * mm),
    ColumnSpec(field='n_med', header='Gruppsjukvårdare (4)', width=30 * mm),
    ColumnSpec(field='n_driv', header='(Reserv-)Förare (8)', width=30 * mm),

]
