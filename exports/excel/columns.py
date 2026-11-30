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

PERSONNEL_WEAPONS = [
    ColumnSpec(field='namn', header='Namn', width=30),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=15),
    ColumnSpec(field='vpn_nr', header='Vapennr', width=20),
    ColumnSpec(field='vpn_rodpunkt', header='RP+OR', width=30),
    ColumnSpec(field='vpn_las', header='Vapenlås', width=20),
    ColumnSpec(field='ksp_grg', header='Ksp/grg', width=15),
    ColumnSpec(field='vpn_kommentar', header='Kommentar', width=30),
    ColumnSpec(field='vpn_inventerat', header='Inventerat', width=15),
]

PRIO_COLUMNS = [
    ColumnSpec(field='befattnings_id', header='PRIO ID', width=20),
    ColumnSpec(field='prio_befattning', header='Befattning PRIO', width=35),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=20),
    ColumnSpec(field='namn', header='Namn', width=30),
    ColumnSpec(field='i_befattning_sedan', header='PRIO-befattning sedan', width=25),
    ColumnSpec(field='befattning', header='Befattning', width=25)
]

PLATOON_COLUMNS = [
    ColumnSpec(field='befattning', header='Befattning', width=25),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=20),
    ColumnSpec(field='namn', header='Namn', width=30),
    ColumnSpec(field='grad', header='Grad', width=25),
    ColumnSpec(field='grad_sedan', header='Sedan', width=25),
    ColumnSpec(field=['befattnings_id', 'prio_befattning'], header='Befattning PRIO', width=35),
    ColumnSpec(field='i_befattning_sedan', header='Sedan', width=25),
]

WEAPONS_COLUMNS = [
    ColumnSpec(field='placering', header='Plac.', width=10),
    ColumnSpec(field='namn', header='Namn', width=40),
    ColumnSpec(field='vpn_nr', header='Vapennr', width=20),
    ColumnSpec(field='vpn_rodpunkt', header='RP+OR', width=30),
    ColumnSpec(field='vpn_las', header='Vapenlås', width=20),
    ColumnSpec(field='ksp_grg', header='Ksp/grg', width=15),
    ColumnSpec(field='vpn_kommentar', header='Kommentar', width=30),
    ColumnSpec(field='vpn_inventerat', header='Inventerat', width=25),
]

COMPETENCY_COLUMNS = [
    ColumnSpec(field='kompetens', header='Kompetens', width=30),
    ColumnSpec(field='year', header='År', width=10),
    ColumnSpec(field='giltig', header='Giltig', width=12),
    ColumnSpec(field='kommentar', header='Kommentar', width=35.8),
]

COMMENT_COLUMNS = [
    ColumnSpec(field='datum', header='Datum', width=30),
    ColumnSpec(field='kommentar', header='Kommentar', width=57.8),
]

PERSON_COLUMNS = [
    ColumnSpec(field='efternamn', header='Efternamn', width=25),
    ColumnSpec(field='fornamn', header='Efternamn', width=15),
    ColumnSpec(field='enhet', header='Enhet', width=15),
    ColumnSpec(field='fodelsedatum', header='Födelsedatum', width=15),
    ColumnSpec(field='epost', header='E-post', width=30),
    ColumnSpec(field='tel1', header='Telefon', width=20),
    ColumnSpec(field='tel2', header='Alt. telefon', width=20),
    ColumnSpec(field='adress', header='Adress', width=25),
    ColumnSpec(field='postnummer', header='Postnummer', width=15),
    ColumnSpec(field='postort', header='Postort', width=15),
    ColumnSpec(field='arbete', header='Arbetsplats', width=30),
    ColumnSpec(field='befattnings_id_prio', header='PRIO id', width=15),
    ColumnSpec(field='befattning_prio_name', header='PRIO befattning', width=25),
    ColumnSpec(field='i_befattning_sedan', header='I befattning sedan', width=10),
    ColumnSpec(field='grad_name', header='Grad', width=20),
    ColumnSpec(field='grad_sedan', header='Grad sedan', width=15),
    ColumnSpec(field='vpn_nr', header='Vapennummer', width=15),
    ColumnSpec(field='vpn_rodpunkt', header='Rödpunkt', width=15),
    ColumnSpec(field='vpn_las', header='Vapenlås', width=15),
    ColumnSpec(field='ksp_grg', header='Ksp/Grg', width=15),
    ColumnSpec(field=['vpn_omrade', 'vpn_placering_number'], header='Placering', width=15)
]
