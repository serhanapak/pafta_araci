"""Synthetic plans with an independent ground truth, a matcher and metamorphic runs.

``uretici`` writes a DXF plan and its ground truth WITHOUT importing any SCA
code; ``eslestirici`` turns an SCA report into detections and scores them
against that truth with criteria fixed in advance; ``kosu`` runs the engine
through its normal entry (``pafta.kat.KatPaftasi``).

Synthetic agreement is not accuracy on real drawings.
"""
