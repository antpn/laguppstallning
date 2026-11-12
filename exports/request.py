from dataclasses import dataclass
from enum import Enum


class ExportFormat(Enum):
    PDF = "pdf"
    XLSX = "xlsx"

    def label(self) -> str:
        labels = {
            ExportFormat.PDF: "PDF",
            ExportFormat.XLSX: "Excel"
        }
        return labels[self]

    def save_dialog_args(self) -> tuple:
        args = {
            ExportFormat.PDF: ("Spara PDF", "", "PDF (*.pdf)"),
            ExportFormat.XLSX: ("Spara XLSX", "", "XLSX (*.xlsx)"),
        }
        return args[self]



class ReportType(Enum):
    CALL_LIST = "call_list"
    PERSONNEL = "personnel"
    PERSONNEL_WEAPONS = "personnel_weapons"
    POSITION_PRIO = "position_prio"
    POSITION_PLATOON = "position_platoon"
    WEAPONS = "weapons"
    PERSON = "person"
    SUMMARY = "summary"

    def label(self) -> str:
        labels = {
            ReportType.CALL_LIST: "Larmlista",
            ReportType.PERSONNEL: "Personallista",
            ReportType.PERSONNEL_WEAPONS: "Personallista - vapen",
            ReportType.POSITION_PRIO: "Befattningslista - PRIO",
            ReportType.POSITION_PLATOON: "Befattningslista - pluton",
            ReportType.WEAPONS: "Kassunlista",
            ReportType.PERSON: "Person",
            ReportType.SUMMARY: "Sammanställning"
        }
        return labels[self]

    def filter_by_unit(self):
        return self in REPORTS_FILTERED_BY_UNIT

REPORTS_FILTERED_BY_UNIT=[ReportType.CALL_LIST, ReportType.PERSONNEL,  ReportType.PERSONNEL_WEAPONS,
                          ReportType.POSITION_PLATOON]

@dataclass
class ExportRequest:
    report: ReportType
    format: ExportFormat
    filter_by: list[int] | int
