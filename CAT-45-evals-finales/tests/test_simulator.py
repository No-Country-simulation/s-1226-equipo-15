from cat45_evals.student_simulator import build_sessions, PROFILES


def test_simulator_builds_three_sessions():
    sessions = build_sessions(PROFILES[0])
    assert set(sessions) == {1, 2, 3}
    assert sum(map(len, sessions.values())) == 6


def test_scenarios_are_deterministic():
    assert build_sessions() == build_sessions()
