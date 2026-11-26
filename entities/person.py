from dataclasses import dataclass
from datetime import date

from entities.entities import Entity
from entities.kommentar import PersonalKommentar
from entities.kompetenser import PersonalKompetenserView


@dataclass
class PersonTable(Entity):
    id: int
    fodelsedatum: str | None
    fornamn: str | None
    efternamn: str | None
    epost: str | None
    tel1: str | None
    tel2: str | None
    adress: str | None
    postnummer: str | None
    postort: str | None
    arbete: str | None
    grad: int | None
    grad_sedan: int | None
    befattning_prio: int | None
    i_befattning_sedan: int | None
    vpn_placering: int | None
    vpn_nr: str | None
    vpn_rodpunkt: str | None
    vpn_las: str | None
    ksp_grg: str | None
    vpn_kommentar: str | None
    vpn_inventerat: str | None


@dataclass
class Person(PersonTable):
    befattnings_id_prio: int | None
    befattning_prio_name: str | None
    befattning_plut_id: int | None
    befattning_plut_name: str | None
    grad_name: str | None
    enhet: str | None
    vpn_placering_number: int | None
    vpn_omrade: str | None


@dataclass
class PersonalShortView(Entity):
    id: int
    enhet: str | None
    befattning: str | None
    efternamn: str | None
    fornamn: str | None
    epost: str | None
    tel1: str | None
    tel2: str | None
    adress: str | None
    postnummer: str | None
    postort: str | None
    arbete: str | None
    befattning: str | None
    prio_befattning: str | None
    i_befattning_sedan: int | None
    grad: str | None
    grad_sedan: int | None


@dataclass
class PersonInCombobox(Entity):
    id: int
    name: str


@dataclass
class PersonalWeapons(Entity):
    id: int | None = None
    vpn_placering: int | None = None
    vpn_nr: str | None = None
    vpn_rodpunkt: str | None = None
    vpn_las: str | None = None
    ksp_grg: str | None = None
    vpn_kommentar: str | None = None
    vpn_inventerat: date | None = None


@dataclass
class PersonalListPDF(Entity):
    enhet: str | None
    befattning: str | None
    namn: str | None
    tel1: str | None
    epost: str | None
    adress: str | None
    tel2: str | None
    arbete: str | None
    fodelsedatum: str | None
    grad: str | None
    grad_sedan: int | None
    befattnings_id: int | None
    prio_befattning: str | None
    i_befattning_sedan: int | None
    vpn_nr: str | None = None
    vpn_rodpunkt: str | None = None
    vpn_las: str | None = None
    ksp_grg: str | None = None
    vpn_kommentar: str | None = None
    vpn_inventerat: date | None = None

@dataclass
class PersonForPdf(Person):
    kompetenser: list[PersonalKompetenserView]
    kommentarer: list[PersonalKommentar]