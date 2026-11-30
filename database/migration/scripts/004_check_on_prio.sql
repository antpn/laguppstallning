-- Check that we don't add the same prio id to multiple persons. For positions that don't allow it.
-- INSERT ON personal
CREATE TRIGGER personal_prio_insert
BEFORE INSERT ON personal
WHEN NEW.befattning_prio IS NOT NULL
BEGIN
  SELECT RAISE(ABORT, 'befattning_prio may only be used once (flera_ok = 0)')
  WHERE (SELECT flera_ok FROM priobefattningar WHERE id = NEW.befattning_prio) = 0
    AND EXISTS (SELECT 1 FROM personal WHERE befattning_prio = NEW.befattning_prio);
END;

-- UPDATE ON personal
CREATE TRIGGER personal_prio_update
BEFORE UPDATE OF befattning_prio ON personal
WHEN NEW.befattning_prio IS NOT NULL
BEGIN
  SELECT RAISE(ABORT, 'befattning_prio may only be used once (flera_ok = 0)')
  WHERE (SELECT flera_ok FROM priobefattningar WHERE id = NEW.befattning_prio) = 0
    AND EXISTS (SELECT 1 FROM personal
                WHERE befattning_prio = NEW.befattning_prio AND id <> OLD.id);
END;

-- befattning_prio: check that flera_ok may be set to 0
CREATE TRIGGER befattning_prio_flera_ok_update
BEFORE UPDATE OF flera_ok ON priobefattningar
WHEN NEW.flera_ok = 0
BEGIN
  SELECT RAISE(ABORT, 'Kan inte sätta flera_ok = 0: id används redan på flera rader i tabell1')
  WHERE (SELECT COUNT(*) FROM personal WHERE befattning_prio = NEW.id) > 1;
END;