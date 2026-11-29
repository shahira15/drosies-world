
CREATE TABLE IF NOT EXISTS profile(key TEXT PRIMARY KEY, val TEXT);
CREATE TABLE IF NOT EXISTS progress(module_id INTEGER PRIMARY KEY, completed INTEGER, ts REAL);
CREATE TABLE IF NOT EXISTS quiz_attempts(id INTEGER PRIMARY KEY, module_id INT, score INT, total INT, ts REAL, answers TEXT);
CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, module_id INT, body TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, name TEXT, discipline TEXT, review_type TEXT,
  is_teaching INT DEFAULT 0, question TEXT DEFAULT '{}', created REAL);
CREATE TABLE IF NOT EXISTS decisions(id INTEGER PRIMARY KEY, project_id INT, text TEXT, kind TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY, ts REAL, project_id INT, actor TEXT, action TEXT, detail TEXT);
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_log BEGIN SELECT RAISE(ABORT,'audit_log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_log BEGIN SELECT RAISE(ABORT,'audit_log is append-only'); END;
CREATE TABLE IF NOT EXISTS search_log(id INTEGER PRIMARY KEY, project_id INT, database TEXT, platform TEXT, searched_on TEXT,
  query TEXT, filters TEXT, n_results INT, n_exported INT, operator TEXT, notes TEXT, access_limits TEXT, export_file TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS refs(id INTEGER PRIMARY KEY, project_id INT, title TEXT, authors TEXT, year TEXT, journal TEXT,
  doi TEXT, pmid TEXT, abstract TEXT, source TEXT, raw TEXT, dup_of INT DEFAULT NULL, dup_reason TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS screening(id INTEGER PRIMARY KEY, project_id INT, ref_id INT, stage TEXT, decision TEXT,
  reason TEXT, reviewer TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS plan_tasks(project_id INT, task_key TEXT, done INT, ts REAL, PRIMARY KEY(project_id, task_key));
CREATE TABLE IF NOT EXISTS extraction(id INTEGER PRIMARY KEY, project_id INT, study_id TEXT, field TEXT, reported_value TEXT,
  unit TEXT, source_doc TEXT, page TEXT, table_fig TEXT, reviewer TEXT, status TEXT, uncertainty TEXT, notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS studies(project_id INT, study_id TEXT, label TEXT, notes TEXT, ts REAL, PRIMARY KEY(project_id, study_id));
CREATE TABLE IF NOT EXISTS reports(project_id INT, report_id TEXT, study_id TEXT, ref_id INT, relation TEXT, ts REAL, PRIMARY KEY(project_id, report_id));
CREATE TABLE IF NOT EXISTS project_forms(project_id INT PRIMARY KEY, workflow TEXT, schema TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS extracted(id INTEGER PRIMARY KEY, project_id INT, study_id TEXT, report_id TEXT, experiment_id TEXT, field TEXT,
  value_raw TEXT, unit_raw TEXT, value_clean REAL, unit_clean TEXT, transform TEXT, source_doc TEXT, page TEXT, table_fig TEXT,
  reviewer TEXT, uncertainty TEXT, missing_reason TEXT, notes TEXT, verification TEXT DEFAULT 'unverified', verifier TEXT,
  supersedes INT, ts REAL);
CREATE TABLE IF NOT EXISTS effect_sizes(effect_id TEXT, project_id INT, study_id TEXT, experiment_id TEXT, measure TEXT, yi REAL, vi REAL,
  control_group_id TEXT, outcome TEXT, timepoint TEXT, group_label TEXT, source TEXT, ts REAL, PRIMARY KEY(project_id, effect_id));
CREATE TABLE IF NOT EXISTS rob(id INTEGER PRIMARY KEY, project_id INT, study_id TEXT, outcome TEXT, tool TEXT, domain TEXT, judgement TEXT,
  support TEXT, reviewer TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS cards(card_key TEXT PRIMARY KEY, ease REAL, interval INT, reps INT, lapses INT, due TEXT, last_reviewed REAL);
CREATE TABLE IF NOT EXISTS contacts(id INTEGER PRIMARY KEY, name TEXT, role TEXT, org TEXT, discipline TEXT, expertise TEXT, how_met TEXT, contact_ok TEXT, notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS interactions(id INTEGER PRIMARY KEY, contact_id INT, date TEXT, kind TEXT, summary TEXT, followup_due TEXT, followup_done INT DEFAULT 0, ts REAL);
CREATE TABLE IF NOT EXISTS credit(id INTEGER PRIMARY KEY, project_id INT, person TEXT, role TEXT, note TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS results(project_id INT, key TEXT, value TEXT, source TEXT, input_hash TEXT, computed_by TEXT, ts REAL, verified_by TEXT, verified_at REAL, verify_note TEXT, PRIMARY KEY(project_id, key));
CREATE TABLE IF NOT EXISTS manuscript_versions(id INTEGER PRIMARY KEY, project_id INT, section TEXT, text TEXT, author TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS ms_claims(id INTEGER PRIMARY KEY, project_id INT, claim TEXT, evidence_key TEXT, status TEXT DEFAULT 'unresolved', ts REAL);
CREATE TABLE IF NOT EXISTS ms_checklist(project_id INT, item TEXT, location TEXT, status TEXT, PRIMARY KEY(project_id, item));
CREATE TABLE IF NOT EXISTS resource_verifications(id INTEGER PRIMARY KEY, url TEXT, verifier TEXT, verified_on TEXT, page_title_seen TEXT, matches_description TEXT, access_cost_seen TEXT, version_or_date_seen TEXT, notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS bookmarks(kind TEXT, ref TEXT, ts REAL, PRIMARY KEY(kind, ref));
CREATE TABLE IF NOT EXISTS collab_interests(id INTEGER PRIMARY KEY, topic TEXT, discipline TEXT, i_offer TEXT, i_seek TEXT, status TEXT DEFAULT 'idea', notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS meetings(id INTEGER PRIMARY KEY, contact_id INT, date TEXT, agenda TEXT, notes TEXT, decisions TEXT, next_steps TEXT, followup_due TEXT DEFAULT '', followup_done INT DEFAULT 0, ts REAL);
CREATE TABLE IF NOT EXISTS authorship_discussions(id INTEGER PRIMARY KEY, project_id INT, contact_id INT, date TEXT, topic TEXT, proposed_position TEXT, proposed_roles TEXT, status TEXT DEFAULT 'open', notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS opp_bookmarks(id INTEGER PRIMARY KEY, name TEXT, url TEXT, kind TEXT, status TEXT DEFAULT 'interested', next_check TEXT DEFAULT '', notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS mentor_candidates(contact_id INTEGER PRIMARY KEY, status TEXT DEFAULT 'considering', what_i_hope TEXT, ask_date TEXT DEFAULT '', notes TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS outreach_drafts(id INTEGER PRIMARY KEY, contact_id INT, template TEXT, text TEXT, status TEXT DEFAULT 'draft', ts REAL);
CREATE TABLE IF NOT EXISTS exam_results(id INTEGER PRIMARY KEY, kind TEXT, seed INT, total INT, correct INT, by_section TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS capstone(item_key TEXT PRIMARY KEY, score INT, note TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS dup_candidates(id INTEGER PRIMARY KEY, project_id INT, ref_a INT, ref_b INT, score REAL, reasons TEXT,
  relation TEXT, status TEXT DEFAULT 'pending', decided_by TEXT, ts REAL);
