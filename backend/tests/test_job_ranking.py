
import json
from datetime import datetime, timezone
from types import SimpleNamespace

from app.api.routes.jobs import (
    EXCLUDED_JOB_STATUSES,
    get_match_category,
    get_ranking_key,
    parse_skills,
)
from app.services.job_discovery_service import is_target_location


# MATCH CATEGORY TESTS

def test_strong_match_category():
    assert get_match_category(85) == "Strong"


def test_good_match_category():
    assert get_match_category(70) == "Good"


def test_moderate_match_category():
    assert get_match_category(55) == "Moderate"


def test_low_match_category():
    assert get_match_category(40) == "Low"


# SKILL PARSING TESTS

def test_parse_skills_from_json():
    skills = parse_skills(
        json.dumps(["Python", "React", "Django"])
    )

    assert skills == ["Python", "React", "Django"]


def test_parse_empty_skills():
    assert parse_skills(None) == []


# RANKING TEST HELPERS

def create_job(
    location="Hyderabad",
    created_at=None,
):
    return SimpleNamespace(
        location=location,
        created_at=created_at or datetime.now(timezone.utc),
    )


def create_match(
    percentage=80,
    experience_gap=0,
):
    return SimpleNamespace(
        match_percentage=percentage,
        experience_gap=experience_gap,
    )


# MATCH PERCENTAGE TEST

def test_higher_match_percentage_ranks_first():
    jobs = [
        (create_job(), create_match(70, 1)),
        (create_job(), create_match(90, 2)),
    ]

    ranked = sorted(jobs, key=get_ranking_key)

    assert ranked[0][1].match_percentage == 90


# EXPERIENCE GAP TEST

def test_smaller_experience_gap_ranks_first():
    jobs = [
        (create_job(), create_match(80, 3)),
        (create_job(), create_match(80, 1)),
    ]

    ranked = sorted(jobs, key=get_ranking_key)

    assert ranked[0][1].experience_gap == 1


# UNKNOWN EXPERIENCE GAP TEST

def test_unknown_experience_gap_ranks_last():
    jobs = [
        (create_job(), create_match(80, None)),
        (create_job(), create_match(80, 2)),
    ]

    ranked = sorted(jobs, key=get_ranking_key)

    assert ranked[0][1].experience_gap == 2


# LOCATION PRIORITY TEST

def test_hyderabad_ranks_before_remote_when_other_values_tie():
    jobs = [
        (create_job("Remote - India"), create_match(80, 1)),
        (create_job("Hyderabad, India"), create_match(80, 1)),
    ]

    ranked = sorted(jobs, key=get_ranking_key)

    assert ranked[0][0].location == "Hyderabad, India"


# JOB FRESHNESS TEST

def test_newer_job_ranks_first_when_other_values_tie():
    old_date = datetime(2026, 12, 1, tzinfo=timezone.utc)
    new_date = datetime(2026, 12, 10, tzinfo=timezone.utc)

    jobs = [
        (
            create_job("Hyderabad", old_date),
            create_match(80, 1),
        ),
        (
            create_job("Hyderabad", new_date),
            create_match(80, 1),
        ),
    ]

    ranked = sorted(jobs, key=get_ranking_key)

    assert ranked[0][0].created_at == new_date


# LOCATION ELIGIBILITY TESTS

def test_hyderabad_location_is_eligible():
    assert is_target_location("Hyderabad, India") is True


def test_remote_india_is_eligible():
    assert is_target_location("Remote - India") is True


def test_remote_without_india_eligibility_is_rejected():
    assert is_target_location(
        "Remote",
        "Remote position. Country eligibility not specified.",
    ) is False


def test_bangalore_location_is_rejected():
    assert is_target_location("Bangalore, India") is False


def test_remote_poland_is_not_india_eligible():
    assert is_target_location(
        "Bangalore, India; Remote, Poland",
        "Candidates must be based in India.",
    ) is False


# JOB STATUS TEST

def test_unavailable_job_statuses_are_excluded():
    expected = {
        "closed",
        "expired",
        "inactive",
        "filled",
    }

    assert EXCLUDED_JOB_STATUSES == expected
