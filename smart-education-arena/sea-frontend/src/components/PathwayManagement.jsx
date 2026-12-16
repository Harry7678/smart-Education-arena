import { useEffect, useState } from "react";

const API = "";

async function request(url, options = {}) {
  const response = await fetch(`${API}${url}`, {
    ...options,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || data.message || `Request failed (${response.status})`);
  }

  return data;
}

export default function PathwayManagement() {
  const [pathways, setPathways] = useState([]);
  const [tracks, setTracks] = useState([]);
  const [combinations, setCombinations] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [pathwaySubjects, setPathwaySubjects] = useState([]);
  const [trackSubjects, setTrackSubjects] = useState([]);
  const [combinationSubjects, setCombinationSubjects] = useState([]);
  const [validation, setValidation] = useState(null);

  const [pathwayId, setPathwayId] = useState("");
  const [trackId, setTrackId] = useState("");
  const [combinationId, setCombinationId] = useState("");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [pathwayForm, setPathwayForm] = useState({
    code: "",
    name: "",
    description: "",
  });

  const [trackForm, setTrackForm] = useState({
    code: "",
    name: "",
    description: "",
  });

  const [combinationForm, setCombinationForm] = useState({
    code: "",
    name: "",
  });

  const [pathwaySubjectId, setPathwaySubjectId] = useState("");
  const [trackSubjectId, setTrackSubjectId] = useState("");
  const [combinationSubjectId, setCombinationSubjectId] = useState("");

  async function loadInitial() {
    try {
      setError("");
      const [p, s] = await Promise.all([
        request("/pathways"),
        request("/subjects"),
      ]);

      setPathways(p);
      setSubjects(s);

      if (p.length && !pathwayId) {
        setPathwayId(String(p[0].id));
      }
    } catch (err) {
      setError(err.message);
    }
  }

  async function loadPathwayDetails(id) {
    if (!id) return;

    try {
      const [t, ps] = await Promise.all([
        request(`/pathways/${id}/tracks`),
        request(`/pathways/${id}/subjects`),
      ]);

      setTracks(t);
      setPathwaySubjects(ps);

      if (t.length) {
        setTrackId(String(t[0].id));
      } else {
        setTrackId("");
        setCombinations([]);
        setTrackSubjects([]);
      }
    } catch (err) {
      setError(err.message);
    }
  }

  async function loadTrackDetails(id) {
    if (!id) return;

    try {
      const [ts, c] = await Promise.all([
        request(`/tracks/${id}/subjects`),
        request(`/tracks/${id}/combinations`),
      ]);

      setTrackSubjects(ts);
      setCombinations(c);

      if (c.length) {
        setCombinationId(String(c[0].id));
      } else {
        setCombinationId("");
        setCombinationSubjects([]);
        setValidation(null);
      }
    } catch (err) {
      setError(err.message);
    }
  }

  async function loadCombinationDetails(id) {
    if (!id) return;

    try {
      const [cs, v] = await Promise.all([
        request(`/combinations/${id}/subjects`),
        request(`/combinations/${id}/validate`),
      ]);

      setCombinationSubjects(cs);
      setValidation(v);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadInitial();
  }, []);

  useEffect(() => {
    if (pathwayId) loadPathwayDetails(pathwayId);
  }, [pathwayId]);

  useEffect(() => {
    if (trackId) loadTrackDetails(trackId);
  }, [trackId]);

  useEffect(() => {
    if (combinationId) loadCombinationDetails(combinationId);
  }, [combinationId]);

  async function perform(action, successMessage) {
    try {
      setBusy(true);
      setError("");
      setMessage("");

      await action();

      setMessage(successMessage);
      await loadInitial();

      if (pathwayId) await loadPathwayDetails(pathwayId);
      if (trackId) await loadTrackDetails(trackId);
      if (combinationId) await loadCombinationDetails(combinationId);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function createPathway(e) {
    e.preventDefault();

    perform(async () => {
      await request("/pathways", {
        method: "POST",
        body: JSON.stringify(pathwayForm),
      });
      setPathwayForm({ code: "", name: "", description: "" });
    }, "Pathway created successfully.");
  }

  function createTrack(e) {
    e.preventDefault();

    if (!pathwayId) {
      setError("Select a pathway first.");
      return;
    }

    perform(async () => {
      await request(`/pathways/${pathwayId}/tracks`, {
        method: "POST",
        body: JSON.stringify(trackForm),
      });
      setTrackForm({ code: "", name: "", description: "" });
    }, "Track created successfully.");
  }

  function createCombination(e) {
    e.preventDefault();

    if (!trackId) {
      setError("Select a track first.");
      return;
    }

    perform(async () => {
      await request(`/tracks/${trackId}/combinations`, {
        method: "POST",
        body: JSON.stringify({
          ...combinationForm,
          source_type: "school",
        }),
      });
      setCombinationForm({ code: "", name: "" });
    }, "Subject combination created successfully.");
  }

  function addPathwaySubject(e) {
    e.preventDefault();

    if (!pathwayId || !pathwaySubjectId) return;

    perform(async () => {
      await request(`/pathways/${pathwayId}/subjects`, {
        method: "POST",
        body: JSON.stringify({
          subject_id: Number(pathwaySubjectId),
          subject_type: "elective",
        }),
      });
      setPathwaySubjectId("");
    }, "Subject linked to pathway.");
  }

  function addTrackSubject(e) {
    e.preventDefault();

    if (!trackId || !trackSubjectId) return;

    perform(async () => {
      await request(`/tracks/${trackId}/subjects`, {
        method: "POST",
        body: JSON.stringify({
          subject_id: Number(trackSubjectId),
          subject_type: "elective",
        }),
      });
      setTrackSubjectId("");
    }, "Eligible elective added to track.");
  }

  function addCombinationSubject(e) {
    e.preventDefault();

    if (!combinationId || !combinationSubjectId) return;

    perform(async () => {
      await request(`/combinations/${combinationId}/subjects`, {
        method: "POST",
        body: JSON.stringify({
          subject_id: Number(combinationSubjectId),
          subject_type: "elective",
        }),
      });
      setCombinationSubjectId("");
    }, "Elective added to combination.");
  }

  async function validateCombination() {
    if (!combinationId) return;

    try {
      setError("");
      const result = await request(
        `/combinations/${combinationId}/validate`
      );
      setValidation(result);
      setMessage("Combination validation completed.");
    } catch (err) {
      setError(err.message);
    }
  }

  function subjectName(id) {
    const subject = subjects.find(
      (item) => Number(item.id) === Number(id)
    );
    return subject
      ? `${subject.subject_name} (${subject.subject_code})`
      : `Subject #${id}`;
  }

  return (
    <section className="panel page-panel">
      <div className="panel-heading">
        <div>
          <h3>Pathways, Tracks & Subject Combinations</h3>
          <p className="muted">
            Manage learning pathways, tracks, eligible electives and
            validate school subject combinations.
          </p>
        </div>
        <span className="tag">{pathways.length} pathways</span>
      </div>

      {message && <p className="success-message">{message}</p>}
      {error && <p className="error-message">{error}</p>}

      <section className="stats-grid">
        <div className="stat-card">
          <span>Pathways</span>
          <strong>{pathways.length}</strong>
        </div>
        <div className="stat-card">
          <span>Tracks</span>
          <strong>{tracks.length}</strong>
        </div>
        <div className="stat-card">
          <span>Combinations</span>
          <strong>{combinations.length}</strong>
        </div>
      </section>

      <div className="panel-heading">
        <div>
          <h3>Create learning pathway</h3>
          <p className="muted">Register a new pathway.</p>
        </div>
      </div>

      <form className="teacher-form" onSubmit={createPathway}>
        <label>
          Pathway code *
          <input
            required
            value={pathwayForm.code}
            onChange={(e) =>
              setPathwayForm({ ...pathwayForm, code: e.target.value })
            }
            placeholder="e.g. STEM"
          />
        </label>

        <label>
          Pathway name *
          <input
            required
            value={pathwayForm.name}
            onChange={(e) =>
              setPathwayForm({ ...pathwayForm, name: e.target.value })
            }
            placeholder="Pathway name"
          />
        </label>

        <label>
          Description
          <input
            value={pathwayForm.description}
            onChange={(e) =>
              setPathwayForm({
                ...pathwayForm,
                description: e.target.value,
              })
            }
            placeholder="Description"
          />
        </label>

        <button type="submit" disabled={busy}>Create pathway</button>
      </form>

      <hr />

      <div className="panel-heading">
        <div>
          <h3>Pathway structure</h3>
          <p className="muted">Select a pathway to manage its tracks and subjects.</p>
        </div>
      </div>

      <label>
        Select pathway
        <select
          value={pathwayId}
          onChange={(e) => setPathwayId(e.target.value)}
        >
          <option value="">Select pathway</option>
          {pathways.map((p) => (
            <option key={p.id} value={p.id}>
              {p.code} — {p.name}
            </option>
          ))}
        </select>
      </label>

      {pathwayId && (
        <>
          <h4>Pathway subjects</h4>

          <form className="teacher-form" onSubmit={addPathwaySubject}>
            <label>
              Select subject
              <select
                required
                value={pathwaySubjectId}
                onChange={(e) => setPathwaySubjectId(e.target.value)}
              >
                <option value="">Choose subject</option>
                {subjects.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.subject_name} ({s.subject_code})
                  </option>
                ))}
              </select>
            </label>
            <button disabled={busy}>Add pathway subject</button>
          </form>

          <ul>
            {pathwaySubjects.map((s) => (
              <li key={s.subject_id}>
                {s.subject_name} ({s.subject_code}) — {s.subject_type}
              </li>
            ))}
          </ul>

          <h4>Create track under selected pathway</h4>

          <form className="teacher-form" onSubmit={createTrack}>
            <label>
              Track code *
              <input
                required
                value={trackForm.code}
                onChange={(e) =>
                  setTrackForm({ ...trackForm, code: e.target.value })
                }
                placeholder="e.g. PHY"
              />
            </label>
            <label>
              Track name *
              <input
                required
                value={trackForm.name}
                onChange={(e) =>
                  setTrackForm({ ...trackForm, name: e.target.value })
                }
                placeholder="Track name"
              />
            </label>
            <label>
              Description
              <input
                value={trackForm.description}
                onChange={(e) =>
                  setTrackForm({
                    ...trackForm,
                    description: e.target.value,
                  })
                }
                placeholder="Description"
              />
            </label>
            <button disabled={busy}>Create track</button>
          </form>

          <h4>Tracks</h4>
          <label>
            Select track
            <select
              value={trackId}
              onChange={(e) => setTrackId(e.target.value)}
            >
              <option value="">Select track</option>
              {tracks.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.code} — {t.name}
                </option>
              ))}
            </select>
          </label>
        </>
      )}

      {trackId && (
        <>
          <hr />
          <h3>Track elective eligibility</h3>

          <form className="teacher-form" onSubmit={addTrackSubject}>
            <label>
              Select eligible elective
              <select
                required
                value={trackSubjectId}
                onChange={(e) => setTrackSubjectId(e.target.value)}
              >
                <option value="">Choose subject</option>
                {subjects.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.subject_name} ({s.subject_code})
                  </option>
                ))}
              </select>
            </label>
            <button disabled={busy}>Add eligible subject</button>
          </form>

          <ul>
            {trackSubjects.map((s) => (
              <li key={s.id}>
                {subjectName(s.subject_id)}
              </li>
            ))}
          </ul>

          <h3>Create subject combination</h3>

          <form className="teacher-form" onSubmit={createCombination}>
            <label>
              Combination code *
              <input
                required
                value={combinationForm.code}
                onChange={(e) =>
                  setCombinationForm({
                    ...combinationForm,
                    code: e.target.value,
                  })
                }
                placeholder="e.g. PHY01"
              />
            </label>
            <label>
              Combination name *
              <input
                required
                value={combinationForm.name}
                onChange={(e) =>
                  setCombinationForm({
                    ...combinationForm,
                    name: e.target.value,
                  })
                }
                placeholder="Combination name"
              />
            </label>
            <button disabled={busy}>Create combination</button>
          </form>

          <label>
            Select combination
            <select
              value={combinationId}
              onChange={(e) => setCombinationId(e.target.value)}
            >
              <option value="">Select combination</option>
              {combinations.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.code} — {c.name}
                </option>
              ))}
            </select>
          </label>
        </>
      )}

      {combinationId && (
        <>
          <hr />
          <h3>Combination electives</h3>

          <form className="teacher-form" onSubmit={addCombinationSubject}>
            <label>
              Select eligible elective
              <select
                required
                value={combinationSubjectId}
                onChange={(e) => setCombinationSubjectId(e.target.value)}
              >
                <option value="">Choose subject</option>
                {subjects
                  .filter((s) =>
                    trackSubjects.some(
                      (ts) => Number(ts.subject_id) === Number(s.id)
                    )
                  )
                  .map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.subject_name} ({s.subject_code})
                    </option>
                  ))}
              </select>
            </label>
            <button
              disabled={busy || combinationSubjects.length >= 3}
            >
              Add elective
            </button>
          </form>

          <p className="muted">
            {combinationSubjects.length} of 3 required electives registered.
          </p>

          <ul>
            {combinationSubjects.map((s) => (
              <li key={s.id}>{subjectName(s.subject_id)}</li>
            ))}
          </ul>

          <button type="button" onClick={validateCombination}>
            Validate combination
          </button>

          {validation && (
            <div className="panel">
              <h4>Validation result</h4>
              <p>
                Electives: {validation.elective_count} /{" "}
                {validation.required_electives}
              </p>
              <p>
                Status: <strong>{validation.status}</strong>
              </p>
              <p>
                {validation.is_complete
                  ? "All three required electives are registered."
                  : "This combination is not yet complete."}
              </p>
            </div>
          )}
        </>
      )}

      <div className="panel-heading">
        <button type="button" onClick={loadInitial} disabled={busy}>
          Refresh data
        </button>
      </div>
    </section>
  );
}
