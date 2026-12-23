"""GS-P03a mutants (case-space section 4): exact replacements on the candidate, count == 1.
Each entry: id -> [(file, old, new), ...]. REQUIRED lists the mandatory 17."""

ET = "src/recoryn/app/export_target.py"
UI = "src/recoryn/ui/content.py"

_ET_TEXT = (__import__("pathlib").Path(__file__).resolve().parents[1] / "candidate" / ET).read_text("utf8")
_S = _ET_TEXT.index("    if text.startswith((")
_E = _ET_TEXT.index("    # 5'. device names")
STEP1 = _ET_TEXT[_S:_E]  # the whole order-1 block, cut from the product text itself

MUTANTS = {
    "MA-02": [(ET, '    if ":" in text[2:]:\n        raise ExportTargetError(EXPORT_TARGET_UNSAFE)\n', "")],
    "MA-03": [(ET, "    if _inside(path, library_root):\n        raise ExportTargetError(EXPORT_TARGET_INSIDE_LIBRARY)\n", "")],
    "MA-04": [(ET, "    try:\n        io.check(path)\n    except (ValidationError, OSError):\n"
               "        raise ExportTargetError(EXPORT_TARGET_UNSAFE) from None\n", "")],
    "MA-05": [(ET, "        os.rename(source, target)  # Windows: fails when the target name exists\n",
               "        os.replace(source, target)\n")],
    "MA-06": [
        (ET, '    temporary = target.path.parent / (TEMPORARY_PREFIX + uuid.uuid4().hex + ".tmp")\n',
         "    temporary = target.path\n"),
        (ET, "    if result.kind != DONE:\n        leftover = _cleanup(io, temporary, identity)\n",
         "    if result.kind != DONE and temporary != target.path:\n"
         "        leftover = _cleanup(io, temporary, identity)\n"),
    ],
    "MA-07": [(ET, "        leftover = _cleanup(io, temporary, identity)\n", "        leftover = None\n")],
    "MA-08": [(ET, "    try:\n        recheck()  # 7: the store's authority right before the publish\n"
               "    except Exception as error:  # noqa: BLE001\n"
               "        return ExportResult(RECHECK_REFUSED, error=error)\n", "")],
    "MA-09": [
        (UI, '        session_id, revision_id = self.session_id, self.revision["revision_id"]\n'
             "        generation, store = self.view_generation, self.store\n",
         "        session_id = self.session_id\n"
         "        generation, store = self.view_generation, self.store\n"),
        (UI, "            export_target.default_name(session_id, revision_id),\n",
         '            export_target.default_name(session_id, self.revision["revision_id"]),\n'),
        (UI, "        library_root = store.library.root\n",
         '        library_root = store.library.root\n        revision_id = self.revision["revision_id"]\n'),
    ],
    "MA-10": [(UI, "            QFileDialog.Option.DontConfirmOverwrite,  # an existing name is refused, not asked\n", "")],
    "MA-11": [(ET, '    return (filename + "." + chosen, chosen) if chosen else (filename, None)\n',
               "    return (filename, chosen) if chosen else (filename, None)\n")],
    "MA-12": [(ET, '    return base in RESERVED_NAMES or name.endswith((".", " "))\n',
               '    return name.endswith((".", " "))\n')],
    "MA-13": [(UI, "    text = _EXPORT_TEXT[code]\n",
               '    text = _EXPORT_TEXT[code] + (f" ({result.error})" if result.error else "")\n')],
    "MA-14": [(ET, "    if io.drive_type(path.anchor) not in DRIVE_ALLOWED:\n"
               "        raise ExportTargetError(EXPORT_TARGET_UNSAFE)\n", "")],
    "MA-16": [(UI, '        if accepted is False:\n            self.status.setText(_EXPORT_TEXT["BUSY"])\n', "")],
    "MA-23": [(ET, STEP1, "    path = Path(text)\n")],
    "MA-24": [(UI, "    args: tuple[object, ...] = error.args if error is not None else ()\n",
               "    args: tuple[object, ...] = error.args if error is not None else ()\n"
               '    if isinstance(error, KeyError):\n        return "EXPORT_SESSION_DELETED"\n')],
    "MA-25": [(UI, '        return "EXPORT_HISTORY_UNAVAILABLE"\n', '        return "EXPORT_FAILED"\n')],
    # optional (contract r4 a.6 and case-space section 4)
    "MA-17": [(ET, "        io.sync(stream)  # 6\n", "")],
    "MA-18": [(ET, '    return base in RESERVED_NAMES or name.endswith((".", " "))\n',
               "    return base in RESERVED_NAMES\n")],
    "MA-20": [(ET, '    if platform != "win32":  # 2: no other platform\'s rename is known not to replace\n'
               "        return ExportResult(PLATFORM_UNSUPPORTED)\n", "")],
    "MA-21": [(UI, "            export_target.default_name(session_id, revision_id),\n",
               '            "transcript.srt",\n')],
    "MA-22": [(ET, '        data = read(target.format).encode("utf-8")  # 3\n',
               '        data = read(target.format).replace("\\n", "\\r\\n").encode("utf-8")  # 3\n')],
    "MA-26": [(ET, "    chosen = FILTERS.get(chosen_filter)\n", '    chosen = FILTERS.get(chosen_filter, "srt")\n')],
    "MA-27": [(UI, "            if self.session_id == session_id and self.view_generation == generation:\n"
               "                self.status.setText(text)\n",
               "            self.status.setText(text)\n")],
    "MA-29": [(UI, '    "EXPORT_FAILED": "전사를 내보내지 못했습니다.",\n',
               '    "EXPORT_FAILED": "전사를 내보내지 못했습니다 · 원본은 보존됩니다.",\n')],
    "MA-30": [(UI, "    elif kind == export_target.PUBLISH_EXISTS:\n        code = \"EXPORT_TARGET_EXISTS\"\n",
               "    elif kind == export_target.PUBLISH_EXISTS:\n        code = \"EXPORT_TARGET_INSIDE_LIBRARY\"\n"),
               (UI, "    if kind == export_target.TARGET_REFUSED and result.code in _EXPORT_TEXT:\n        code = result.code\n",
                "    if kind == export_target.TARGET_REFUSED and result.code in _EXPORT_TEXT:\n"
                "        code = {\"EXPORT_TARGET_EXISTS\": \"EXPORT_TARGET_INSIDE_LIBRARY\",\n"
                "                \"EXPORT_TARGET_INSIDE_LIBRARY\": \"EXPORT_TARGET_EXISTS\"}.get(result.code, result.code)\n")],
    "MA-31": [(ET, "from recoryn.storage import _safe\n",
               "from recoryn.storage import _safe\nfrom recoryn.ui.content import _DELETED_CODES  # noqa: F401\n")],
}

REQUIRED = [
    "MA-02", "MA-03", "MA-04", "MA-05", "MA-06", "MA-07", "MA-08", "MA-09", "MA-10",
    "MA-11", "MA-12", "MA-13", "MA-14", "MA-16", "MA-23", "MA-24", "MA-25",
]
OPTIONAL = ["MA-17", "MA-18", "MA-20", "MA-21", "MA-22", "MA-26", "MA-27", "MA-29", "MA-30", "MA-31"]

DETECT = {  # hand table: the rows each mutant must fail in (case-space section 4)
    "MA-02": ["TP-06"], "MA-03": ["TP-14", "TP-15"], "MA-04": ["TP-12"],
    "MA-05": ["TA-05", "TW-03"], "MA-06": ["TA-03"],
    "MA-07": ["TA-03", "TA-04", "TA-05", "TA-06", "TA-08"], "MA-08": ["TR-03"],
    "MA-09": ["TR-01", "TR-02"], "MA-10": ["TD-01"],
    "MA-11": ["TF-09", "TF-10", "TF-11", "TF-12"], "MA-12": ["TP-07"], "MA-13": ["TW-02"],
    "MA-14": ["TP-10"], "MA-16": ["TU-02"],
    "MA-23": ["TP-01", "TP-02", "TP-03", "TP-04", "TP-05", "TP-06"],
    "MA-24": ["TW-01"], "MA-25": ["TR-05"],
    "MA-17": ["TA-04"], "MA-18": ["TP-08", "TP-09"], "MA-20": ["TA-09"], "MA-21": ["TD-01"],
    "MA-22": ["TF-01"], "MA-26": ["TF-15"], "MA-27": ["TR-02"], "MA-29": ["TW-01"],
    "MA-30": ["TV-01", "TV-02"], "MA-31": ["TA-01"],
}
