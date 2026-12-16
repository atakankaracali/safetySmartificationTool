import numpy as np
from src.dataLoader import loadBuilding
from src.ranking import nonDominatedMask
from src.pipeline import runMethod


def testDominatedCombinationIsRemoved():
    normalised = np.array([
        [0.9, 0.9, 0.9, 0.9],
        [0.5, 0.5, 0.5, 0.5],
        [1.0, 0.1, 0.5, 0.5],
    ])
    assert nonDominatedMask(normalised).tolist() == [True, False, True]


def testScoresAreBetweenZeroAndOneAndSorted():
    result = runMethod(loadBuilding("t0"))
    scores = [c["S"] for c in result["ranked"]]
    assert all(0 <= s <= 1 for s in scores)
    assert scores == sorted(scores, reverse=True)


def testOnlyNonDominatedCombinationsAreRanked():
    result = runMethod(loadBuilding("t0"))
    stats = result["rankingStats"]
    assert 0 < stats["nonDominated"] <= stats["afterMinimumSafety"]