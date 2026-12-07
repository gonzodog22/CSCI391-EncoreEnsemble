from pydantic import BaseModel, Field
from typing import Literal

class Track(BaseModel):
    title: str
    artist: str
    recording_mbid: str
    evidence: str


class Proposal(BaseModel):
    version: Literal["1.0"]
    run_id: str
    agent: Literal["lb_curator", "lastfm_curator"]
    tracks: list[Track] = Field(min_length=1)
    rationale: str


class Objection(BaseModel):
    recording_mbid: str
    reason: str
    evidence: str


class Critique(BaseModel):
    version: Literal["1.0"]
    run_id: str
    agent: Literal["lb_curator", "lastfm_curator"]
    target: Literal["lb_curator", "lastfm_curator"]
    objections: list[Objection]


class Verdict(BaseModel):
    version: Literal["1.0"]
    run_id: str
    tracks: list[Track]
    accepted_objections: list[Objection]
    reasoning: str

class ValidatorVerdict(BaseModel):
    verdict: Literal["pass", "revise", "block"]
    reason: str

