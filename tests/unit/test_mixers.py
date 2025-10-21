from macro.mixers import mix_mean, mix_median, mix_weighted, mix_min_abs


def test_mix_mean():
    assert mix_mean([1, 2, 3]) == 2


def test_mix_median():
    assert mix_median([1, 100, 2]) == 2


def test_mix_weighted():
    assert mix_weighted([1, 2, 3], [1, 1, 2]) == (1*1 + 2*1 + 3*2)/4


def test_mix_min_abs():
    assert mix_min_abs([-5, -1, 2, 10]) == -1
