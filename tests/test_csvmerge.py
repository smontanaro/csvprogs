#!/usr/bin/env python

import csv
import io
import subprocess

from tests import FIRST, SECOND, MERGED, SECOND_SHORT, MERGED_SHORT, EMPTY, MERGED_SECS

def test_bad_cli():
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "date,time"], stdout=subprocess.PIPE, stderr=None)
    assert result.returncode != 0

def test_merge():
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "time", "-d", "time", FIRST, SECOND], stdout=subprocess.PIPE, stderr=None)
    assert result.returncode == 0
    with open(MERGED, "rb") as merged:
        assert result.stdout == merged.read()

def test_merge_without_date_keys(tmp_path):
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"
    first.write_text("id,name\n1,Ada\n3,Lin\n", encoding="utf-8")
    second.write_text("id,name\n2,Max\n", encoding="utf-8")
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "id", first, second], stdout=subprocess.PIPE, text=True)
    assert result.returncode == 0
    assert list(csv.DictReader(io.StringIO(result.stdout))) == [
        {"id": "1", "name": "Ada"},
        {"id": "2", "name": "Max"},
        {"id": "3", "name": "Lin"},
    ]

def test_merge_header_only():
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "time", "-d", "time", EMPTY], stdout=subprocess.PIPE)
    assert result.returncode == 0
    assert result.stdout.strip() == b"time,close"

def test_merge_empty():
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "time", "-d", "time", "-F", "%Y-%m-%dT%H:%M", FIRST, EMPTY],
        stdout=subprocess.PIPE, stderr=None)
    assert result.returncode == 0
    with open(FIRST, "rb") as merged:
        assert result.stdout.replace(b"\r\n", b"\n") == merged.read()

def test_merge_short():
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "time", "-d", "time", FIRST, SECOND_SHORT],
        stdout=subprocess.PIPE, stderr=None)
    assert result.returncode == 0
    with open(MERGED_SHORT, "rb") as merged:
        assert result.stdout == merged.read()

def test_merge_date_format():
    result = subprocess.run(["python", "-m", "csvprogs.csvmerge",
        "-k", "time", "-d", "time", "-F", "%Y-%m-%dT%H:%M:%S",
        FIRST, SECOND], stdout=subprocess.PIPE, stderr=None)
    assert result.returncode == 0
    with open(MERGED_SECS, "rb") as merged:
        assert result.stdout == merged.read()
