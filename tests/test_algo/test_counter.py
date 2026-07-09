"""Tests for exercise counting."""

from algo.scoring.counter import COUNTING_PARAMS, ExerciseCounter


def test_counting_params_exist():
    """All major actions should have counting parameters."""
    for action in ["squat", "pushup", "lunge", "deadlift"]:
        assert action in COUNTING_PARAMS


def test_squat_counting():
    """Simulate a squat rep sequence and verify count."""
    counter = ExerciseCounter()

    # Simulate 60 frames: standing -> squat -> standing
    angles = []
    for i in range(60):
        if i < 15:
            knee = 170.0  # standing
        elif i < 35:
            knee = 50.0   # deep squat (must be below min_angle=60)
        else:
            knee = 170.0  # standing up
        angles.append({"left_knee": knee, "right_knee": knee})

    for i, angle in enumerate(angles):
        counter.update("squat", angle, frame_index=i)

    # Should have detected at least 1 rep
    assert counter.get_count("squat") >= 1


def test_multiple_reps():
    """Simulate multiple squat reps."""
    counter = ExerciseCounter()
    frames_per_rep = 60
    num_reps = 3

    for rep in range(num_reps):
        base = rep * frames_per_rep
        for i in range(frames_per_rep):
            if i < 15:
                knee = 170.0
            elif i < 35:
                knee = 50.0   # deep squat (must be below min_angle=60)
            else:
                knee = 170.0
            counter.update(
                "squat",
                {"left_knee": knee, "right_knee": knee},
                frame_index=base + i,
            )

    assert counter.get_count("squat") >= num_reps


def test_no_count_for_unknown_action():
    """Unknown actions should not increment count."""
    counter = ExerciseCounter()
    for i in range(30):
        counter.update("unknown", {"left_knee": 100.0}, frame_index=i)
    assert counter.get_count("unknown") == 0


def test_reset():
    """Reset should clear all counts."""
    counter = ExerciseCounter()
    for i in range(30):
        counter.update("squat", {"left_knee": 100.0}, frame_index=i)
    counter.reset()
    assert counter.get_count("squat") == 0
