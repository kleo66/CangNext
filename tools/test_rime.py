"""Integration tests against librime in an isolated Windows profile.

Never reads %APPDATA%/Rime. Only the expressly supplied public Weasel
installation, project files, and public prediction DB are used.
Rime C ABI: https://github.com/rime/librime/blob/1.13.1/src/rime_api.h
"""
from __future__ import annotations
import argparse
import ctypes as C
from pathlib import Path
import re
import shutil
import statistics
import tempfile
import time
import os
import hashlib

ROOT = Path(__file__).resolve().parents[1]
SHA256 = '2a5a2b7c77f8f3d7c0836dfc8fd8b791ac2574d8bd93a3a2baaae1ee4861f5be'


class Traits(C.Structure):
    _fields_ = [('data_size', C.c_int), ('shared_data_dir', C.c_char_p), ('user_data_dir', C.c_char_p),
                ('distribution_name', C.c_char_p), ('distribution_code_name', C.c_char_p),
                ('distribution_version', C.c_char_p), ('app_name', C.c_char_p),
                ('modules', C.POINTER(C.c_char_p)), ('min_log_level', C.c_int), ('log_dir', C.c_char_p),
                ('prebuilt_data_dir', C.c_char_p), ('staging_dir', C.c_char_p)]


class Composition(C.Structure):
    _fields_ = [('length', C.c_int), ('cursor_pos', C.c_int), ('sel_start', C.c_int),
                ('sel_end', C.c_int), ('preedit', C.c_char_p)]


class Candidate(C.Structure):
    _fields_ = [('text', C.c_char_p), ('comment', C.c_char_p), ('reserved', C.c_void_p)]


class Menu(C.Structure):
    _fields_ = [('page_size', C.c_int), ('page_no', C.c_int), ('is_last_page', C.c_int),
                ('highlighted_candidate_index', C.c_int), ('num_candidates', C.c_int),
                ('candidates', C.POINTER(Candidate)), ('select_keys', C.c_char_p)]


class Context(C.Structure):
    _fields_ = [('data_size', C.c_int), ('composition', Composition), ('menu', Menu),
                ('commit_text_preview', C.c_char_p), ('select_labels', C.POINTER(C.c_char_p))]


class Commit(C.Structure):
    _fields_ = [('data_size', C.c_int), ('text', C.c_char_p)]


def sized(kind):
    v = kind()
    v.data_size = C.sizeof(kind) - C.sizeof(C.c_int)
    return v


class Engine:
    def __init__(self, weasel, profile):
        self.lib = C.CDLL(str(weasel / 'rime.dll'))
        self.profile = profile
        def bind(name, args, restype):
            f = getattr(self.lib, name)
            f.argtypes, f.restype = args, restype
            return f
        sid = C.c_size_t
        self.setup = bind('RimeSetup', [C.POINTER(Traits)], None)
        self.initialize = bind('RimeInitialize',[C.POINTER(Traits)],None)
        self.finalize = bind('RimeFinalize',[],None)
        self.start_maintenance = bind('RimeStartMaintenance',[C.c_int],C.c_int)
        self.join = bind('RimeJoinMaintenanceThread',[],None)
        self.create = bind('RimeCreateSession',[],sid)
        self.destroy = bind('RimeDestroySession',[sid],C.c_int)
        self.select = bind('RimeSelectSchema',[sid,C.c_char_p],C.c_int)
        self.process = bind('RimeProcessKey',[sid,C.c_int,C.c_int],C.c_int)
        self.get_context = bind('RimeGetContext',[sid,C.POINTER(Context)],C.c_int)
        self.free_context = bind('RimeFreeContext',[C.POINTER(Context)],C.c_int)
        self.get_commit = bind('RimeGetCommit',[sid,C.POINTER(Commit)],C.c_int)
        self.free_commit = bind('RimeFreeCommit',[C.POINTER(Commit)],C.c_int)
        self.clear = bind('RimeClearComposition',[sid],None)
        self.set_option = bind('RimeSetOption',[sid,C.c_char_p,C.c_int],None)
        self.get_option = bind('RimeGetOption',[sid,C.c_char_p],C.c_int)
        self.get_property = bind('RimeGetProperty',[sid,C.c_char_p,C.c_void_p,C.c_size_t],C.c_int)
        self.traits = sized(Traits)
        self.traits.shared_data_dir = os.fsencode(weasel / 'data')
        self.traits.user_data_dir = os.fsencode(profile)
        self.traits.prebuilt_data_dir = os.fsencode(weasel / 'data')
        self.traits.staging_dir = os.fsencode(profile / 'build')
        self.traits.log_dir = os.fsencode(profile / 'logs')
        self.traits.distribution_name = b'CangNext test'
        self.traits.distribution_code_name = b'CangNextTest'
        self.traits.distribution_version = b'0.7.0'
        self.traits.app_name = b'rime.cangnext-tests'
        self.traits.min_log_level = 2
        self.setup(C.byref(self.traits))
        self.initialize(C.byref(self.traits))
        self.start_maintenance(1)
        self.join()
        self.session = self.create()
        if not self.session or not self.select(self.session,b'cangnext'):
            raise RuntimeError('CangNext could not be deployed/selected; inspect the isolated logs')

    def candidates(self):
        obj = sized(Context)
        if not self.get_context(self.session,C.byref(obj)):
            return []
        try:
            return [obj.menu.candidates[i].text.decode('utf-8') for i in range(obj.menu.num_candidates)]
        finally:
            self.free_context(C.byref(obj))

    def preedit(self):
        obj=sized(Context)
        if not self.get_context(self.session,C.byref(obj)):
            return ''
        try:
            return obj.composition.preedit.decode('utf-8') if obj.composition.preedit else ''
        finally:
            self.free_context(C.byref(obj))

    def property(self, name):
        buf=C.create_string_buffer(64)
        if self.get_property(self.session,name.encode('ascii'),buf,len(buf)):
            return buf.value.decode('ascii')
        return ''

    def take_commit(self):
        obj = sized(Commit)
        if not self.get_commit(self.session,C.byref(obj)):
            return ''
        try:
            return obj.text.decode('utf-8') if obj.text else ''
        finally:
            self.free_commit(C.byref(obj))

    def keys(self, text):
        for key in text:
            self.process(self.session,ord(key),0)

    def reset(self, prediction=False):
        self.set_option(self.session,b'prediction',0)
        self.set_option(self.session,b'ascii_mode',0)
        self.clear(self.session)
        self.take_commit()
        self.set_option(self.session,b'prediction',int(prediction))

    def query(self, code, prediction=False):
        self.reset(prediction)
        self.keys(code)
        return self.candidates()

    def close(self):
        self.destroy(self.session)
        self.finalize()


def common_aliases():
    source = (ROOT/'rime/lua/cangnext_cangjie3_aliases.lua').read_text(encoding='utf-8')
    exact = source.split('  prefixes = {')[0]
    result = []
    for line in exact.splitlines():
        row = re.match(r'\s*\["([a-y]+)"\] = (.*)',line)
        if row:
            for encoded in re.findall(r'\{"((?:\\\d{3})+)", true\}',row[2]):
                char = bytes(int(b) for b in re.findall(r'\\(\d{3})',encoded)).decode('utf-8')
                result.append((row[1],char))
    return result


def run(engine):
    for code,want in [('igp','應'),('iogp','應'),('hi','鬼'),('ql','排'),('lv','數'),('ir','台')]:
        actual = engine.query(code)
        assert actual and actual[0] == want, (code,want,actual)
        print(f'PASS {code} -> {actual[0]}')
    assert not engine.query('hiw'), 'Invalid input incorrectly produced candidates'
    engine.process(engine.session,0xff08,0)  # BackSpace
    assert engine.candidates()[0] == '鬼'
    print('PASS hiw produces no suggestions; BackSpace recovers hi')
    assert engine.query('hoami')[0] == '得'
    engine.query('hoahi')
    assert engine.preedit().startswith('hoah') and not engine.preedit().startswith('hoahi'), engine.preedit()
    assert not engine.candidates()
    engine.keys(' ')
    assert engine.take_commit() == '' and not engine.preedit(), 'Space accepted invalid raw letters'
    print('PASS hoahi rejects final i; Space clears without raw commit')
    engine.query('awe')
    assert engine.preedit().startswith('aw') and not engine.preedit().startswith('awe'), engine.preedit()
    print('PASS awe rejects e immediately')
    engine.query('hoah')
    engine.process(engine.session,0xff0d,0)  # Return
    assert engine.take_commit() == 'hoah'
    print('PASS Enter alone commits raw letters')
    print('Native sound adapter present:',engine.property('_cangnext_beep_available'))
    assert engine.property('_cangnext_beep_available') == '1', 'Native sound adapter did not load'
    for code,committed,want in [('wfyr','點','解'),('ir','台','灣'),('lv','數','字'),('igp','應','該')]:
        assert engine.query(code,True)[0] == committed
        engine.keys(' ')
        assert engine.take_commit() == committed
        actual = engine.candidates()
        assert actual and actual[0] == want, (code,want,actual)
        print(f'PASS {committed} -> {actual[0]} prediction')
    engine.keys('.')
    assert engine.take_commit() == '。'
    engine.reset(True)
    engine.keys('@')
    assert engine.take_commit() == '@' and not engine.candidates()
    print('PASS Chinese period and @ directly committed')
    # Toggle through the option callback (same guard used by physical Shift).
    engine.query('ql',True)
    engine.set_option(engine.session,b'ascii_mode',1)
    assert not engine.candidates() and not engine.get_option(engine.session,b'prediction')
    engine.set_option(engine.session,b'ascii_mode',0)
    assert engine.get_option(engine.session,b'prediction')
    print('PASS English-mode prediction guard')
    aliases = common_aliases()
    assert len(aliases) == 466, len(aliases)
    missing = []
    for code,char in aliases:
        if char not in engine.query(code):
            missing.append((code,char))
    print(f'CJ3 compatibility (first 9 candidates): {len(aliases)-len(missing)}/{len(aliases)}')
    if missing:
        print('Missing first-page aliases:',missing)
    timings = {}
    for key in 'nqhm':
        times=[]
        for _ in range(12):
            engine.reset(False)
            t0=time.perf_counter()
            engine.keys(key)
            engine.candidates()
            times.append((time.perf_counter()-t0)*1000)
        timings[key]=round(statistics.median(times),2)
    print('Median key + first page in milliseconds:',timings)
    return missing


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--weasel-dir',type=Path,required=True)
    p.add_argument('--public-db',type=Path,required=True)
    p.add_argument('--scratch-parent',type=Path,default=None,help='Optional parent for a new disposable test directory')
    args=p.parse_args()
    weasel=args.weasel_dir.resolve()
    db=args.public_db.resolve()
    assert hashlib.sha256(db.read_bytes()).hexdigest() == SHA256, 'Prediction database is not the pinned public file'
    if args.scratch_parent:
        args.scratch_parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='cangnext-test-',dir=args.scratch_parent) as path:
        profile=Path(path).resolve()
        (profile/'logs').mkdir()
        shutil.copytree(ROOT/'rime',profile,dirs_exist_ok=True)
        shutil.copy2(db,profile/'predict-cangnext.db')
        (profile/'default.custom.yaml').write_text('patch:\n  schema_list:\n    - {schema: cangnext}\n',encoding='utf-8')
        engine=Engine(weasel,profile)
        try:
            missing=run(engine)
        finally:
            engine.close()
        if missing:
            raise SystemExit(1)


if __name__=='__main__':
    main()
