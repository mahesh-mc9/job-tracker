"""Offline integration tests. Only project code and public profiles enter the sandbox."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class TrackerTest(unittest.TestCase):
    def exercise(self, script, profile="profile.json"):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            package = Path(folder, "job_tracker")
            package.mkdir()
            for path in (root / "job_tracker").glob("*.py"):
                shutil.copy(path, package)
            for path in [root / "run_update.py", root / "profile.json"]:
                shutil.copy(path, folder)
            public = Path(folder, "profiles")
            public.mkdir()
            for path in (root / "profiles").glob("*.json"):
                if not path.name.endswith(".local.json"):
                    shutil.copy(path, public)
            result = subprocess.run(
                [sys.executable, "-X", "utf8", "-c", script], cwd=folder,
                env=dict(os.environ, JOB_PROFILE=profile, PYTHONOPTIMIZE="0"),
                capture_output=True, encoding="utf8", timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_offline_update(self):
        self.exercise("""
from pathlib import Path
from unittest.mock import patch
from openpyxl import load_workbook
import run_update
from job_tracker import store, build_excel, telegram_send
from job_tracker.settings import P

assert P.name == 'Data Analyst'
assert Path(P.data_dir) == Path.cwd() / 'data' / 'jobs-Data_Analyst'
assert Path(telegram_send.CONFIG) == Path.cwd() / 'telegram_config.json'
job = dict(job_id='42', title='Data Analyst', company='Example',
           location='Toronto', description='Excel and SQL', directness=60)
with patch('job_tracker.scrape_jobs.scrape_all', side_effect=lambda: [job.copy()]) as scrape, patch('job_tracker.telegram_send._post') as post:
    assert run_update.main() == 0
    assert run_update.main() == 0
    assert scrape.call_count == 1
    wb = load_workbook(build_excel.OUT)
    assert wb['All Jobs']['C2'].value == job['title']
    wb['Direct HR Contact'].cell(2, build_excel.IDX['Notes'], 'Interview')
    wb.save(build_excel.OUT)
    assert run_update.main(force=True) == 0
    assert store.load_master()['42']['notes'] == 'Interview'
    assert store.load_history()[-1]['new_jobs'] == 0
    daily = next(Path(P.data_dir).glob('*Daily*.xlsx'))
    assert 'New Today' in load_workbook(daily).sheetnames
    assert P.name in Path(P.data_dir, 'latest_digest.txt').read_text(encoding='utf8')
    post.assert_not_called()
    with patch('job_tracker.telegram_send.load_config', return_value=dict(bot_token='fake', chat_id='1', enabled=True)):
        post.return_value = {'ok': True}
        assert telegram_send.send_document(daily)[0]
        assert post.call_args.args[1] == 'sendDocument'
""")

    def test_profiles(self):
        self.exercise("""
from pathlib import Path
from job_tracker.settings import Profile, P
from job_tracker import relevance, roles, scrape_jobs
from unittest.mock import patch

profiles = [Profile(str(p)) for p in Path('profiles').glob('*.json')] + [Profile('profile.json')]
assert len(set(p.data_dir for p in profiles)) == len(profiles)
assert roles.role_of('Help Desk Lead') == 'Team Lead'
assert relevance.score('Help Desk')[1] == P.verdict_core
assert relevance.score('Accountant')[1] == P.verdict_unrelated
with patch('job_tracker.scrape_jobs.get', return_value='') as get:
    scrape_jobs.collect_listings(False)
    assert len(get.call_args_list) == 3
    assert 'location=Ireland' in get.call_args.args[0]
""", "profiles/_template.json")
