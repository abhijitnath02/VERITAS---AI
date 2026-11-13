import { useEffect, useState } from "react";
import {
BrowserRouter,
Routes,
Route,
Link,
useLocation,
} from "react-router-dom";

import History from "./pages/History";
import AnalysisDetails from "./pages/AnalysisDetails";
import Dashboard from "./pages/Dashboard";

import "./App.css";

/* ==========================================================
LAYOUT
========================================================== */

function Layout({ backendConnected, backendChecking, children }) {
const location = useLocation();

const isFactCheckPage = location.pathname === "/";

const isHistoryPage =
location.pathname === "/history" ||
location.pathname.startsWith("/history/");

const isDashboardPage =
location.pathname === "/dashboard";

return ( <div className="app">

  {/* ====================================================
      HEADER
      ==================================================== */}

  <header className="header">

    <Link to="/" className="logo">

      <div className="logo-mark">
        V
      </div>

      <div>
        <h1>
          VeritasAI
        </h1>

        <span>
          Evidence-Based AI Verification
        </span>
      </div>

    </Link>


    <div className="header-actions">

      <nav className="navigation">

        <Link
          to="/dashboard"
          className={`nav-link ${
            isDashboardPage ? "active" : ""
          }`}
        >
          Dashboard
        </Link>


        <Link
          to="/"
          className={`nav-link ${
            isFactCheckPage ? "active" : ""
          }`}
        >
          Fact Check
        </Link>


        <Link
          to="/history"
          className={`nav-link ${
            isHistoryPage ? "active" : ""
          }`}
        >
          History
        </Link>

      </nav>


      {/* Backend Status */}

      <div
        className={`backend-status ${
          backendChecking
            ? ""
            : backendConnected
            ? "backend-online"
            : "backend-offline"
        }`}
      >

        <span
          className={`status-dot ${
            backendChecking
              ? ""
              : backendConnected
              ? "connected"
              : "disconnected"
          }`}
        ></span>

        {backendChecking
          ? "Checking..."
          : backendConnected
          ? "Backend Online"
          : "Backend Offline"}

      </div>

    </div>

  </header>


  {/* ====================================================
      PAGE CONTENT
      ==================================================== */}

  {children}


  {/* ====================================================
      FOOTER
      ==================================================== */}

  <footer className="footer">

    <span>
      VeritasAI
    </span>

    <span>
      Evidence-Based LLM Verification System,
      Developed by ABHIJIT NATH
    </span>

  </footer>

</div>


);
}

/* ==========================================================
FACT CHECK PAGE
========================================================== */

function FactCheck({
backendConnected,
backendChecking,
setBackendConnected,
}) {

const [response, setResponse] = useState("");
const [result, setResult] = useState(null);
const [loading, setLoading] = useState(false);
const [error, setError] = useState("");

/* ========================================================
FACT CHECK REQUEST
======================================================== */

const handleFactCheck = async () => {


if (!response.trim()) {

  setError(
    "Please enter an AI-generated response to verify."
  );

  return;
}


setLoading(true);
setError("");
setResult(null);


try {

  const res = await fetch(
    "http://127.0.0.1:8000/api/factcheck/",
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        response: response,
      }),
    }
  );


  if (!res.ok) {

    throw new Error(
      `Server error: ${res.status}`
    );

  }


  const data = await res.json();

  setResult(data);
  setBackendConnected(true);

} catch (err) {

  console.error(
    "Fact check request failed:",
    err
  );

  setError(
    "Unable to connect to the VeritasAI backend. Make sure FastAPI is running."
  );

  setBackendConnected(false);

} finally {

  setLoading(false);

}


};

/* ========================================================
STATUS CLASS
======================================================== */

const getStatusClass = (status) => {


if (status === "SUPPORTED") {
  return "supported";
}

if (status === "CONTRADICTED") {
  return "contradicted";
}

return "insufficient";


};

/* ========================================================
FORMAT SCORE
======================================================== */

const formatPercentage = (value) => {


if (typeof value !== "number") {
  return "N/A";
}

return `${(value * 100).toFixed(1)}%`;


};

/* ========================================================
CONTRADICTION EXPLANATION
======================================================== */

const getVerdictExplanation = (item) => {


if (item.verdict === "SUPPORTED") {

  return "The available evidence supports the factual claim.";

}


if (
  item.verdict === "CONTRADICTED" &&
  item.best_evidence?.reversed_relationship
) {

  return (
    "The evidence indicates the relationship is reversed: " +
    "the evidence supports the opposite subject-object relationship."
  );

}


if (item.verdict === "CONTRADICTED") {

  return (
    "The available evidence conflicts with the factual claim."
  );

}


return (
  "The available evidence is not sufficient to confidently verify this claim."
);


};

/* ========================================================
PAGE
======================================================== */

return (


<main className="main">

  {/* ==================================================
      HERO
      ================================================== */}

  <section className="hero-section">

    <div className="hero-badge">
      AI HALLUCINATION DETECTION
    </div>


    <h2>
      Verify AI-generated
      <span> facts with evidence.</span>
    </h2>


    <p>
      Paste an AI-generated response below.
      VeritasAI extracts factual claims, searches
      for evidence, and evaluates their truthfulness.
    </p>

  </section>


  {/* ==================================================
      INPUT CARD
      ================================================== */}

  <section className="input-card">

    <div className="section-header">

      <div>

        <h3>
          AI Response
        </h3>

        <p>
          Enter the response you want to fact-check.
        </p>

      </div>


      <span className="input-label">
        FACT CHECK
      </span>

    </div>


    <textarea
      value={response}
      onChange={(e) => {

        setResponse(e.target.value);

        setError("");

      }}
      placeholder="Paste an AI-generated response here..."
      rows={8}
    />


    <div className="input-footer">

      <span>
        {response.length} characters
      </span>


      <button
        className="fact-check-button"
        onClick={handleFactCheck}
        disabled={
          loading ||
          backendChecking ||
          !backendConnected
        }
      >

        {loading
          ? "Analyzing..."
          : backendChecking
          ? "Checking Backend..."
          : backendConnected
          ? "Fact Check Response →"
          : "Backend Offline"}

      </button>

    </div>

  </section>


  {/* ==================================================
      ERROR
      ================================================== */}

  {error && (

    <div className="error-message">

      <strong>
        Error:
      </strong>{" "}

      {error}

    </div>

  )}


  {/* ==================================================
      RESULTS
      ================================================== */}

  {result && (

    <section className="results-section">

      {/* =================================================
          RESULTS HEADER
          ================================================= */}

      <div className="results-header">

        <div>

          <div className="hero-badge">
            VERIFICATION RESULTS
          </div>

          <h2>
            Analysis Complete
          </h2>

        </div>


        <div
          className={`overall-status ${getStatusClass(
            result.overall_status
          )}`}
        >

          <span
            className={`status-dot ${getStatusClass(
              result.overall_status
            )}`}
          ></span>

          {result.overall_status}

        </div>

      </div>


      {/* =================================================
          SUMMARY
          ================================================= */}

      <div className="summary-grid">

        <div className="summary-card">

          <span className="summary-label">
            OVERALL STATUS
          </span>

          <strong>
            {result.overall_status}
          </strong>

        </div>


        <div className="summary-card">

          <span className="summary-label">
            CLAIMS DETECTED
          </span>

          <strong>
            {result.claim_count}
          </strong>

        </div>


        <div className="summary-card">

          <span className="summary-label">
            ANALYSIS ID
          </span>

          <strong className="analysis-id">
            {result.analysis_id}
          </strong>

        </div>

      </div>


      {/* =================================================
          CLAIMS
          ================================================= */}

      <div className="claims-container">

        {result.results?.map(
          (item, index) => {

            const evidence =
              item.best_evidence;

            return (

              <article
                className="claim-card"
                key={`${result.analysis_id}-${index}`}
              >

                {/* Claim Header */}

                <div className="claim-top">

                  <span className="claim-number">
                    CLAIM {index + 1}
                  </span>


                  <span
                    className={`verdict ${getStatusClass(
                      item.verdict
                    )}`}
                  >
                    {item.verdict}
                  </span>

                </div>


                {/* Claim */}

                <h3 className="claim-text">
                  "{item.claim}"
                </h3>


                {/* =================================================
                    VERDICT EXPLANATION
                    ================================================= */}

                <div
                  className={`verdict-explanation ${getStatusClass(
                    item.verdict
                  )}`}
                >

                  <div className="verdict-explanation-title">

                    {item.verdict === "SUPPORTED"
                      ? "WHY THIS CLAIM WAS SUPPORTED"
                      : item.verdict === "CONTRADICTED"
                      ? "WHY THIS CLAIM WAS CONTRADICTED"
                      : "WHY THIS CLAIM COULD NOT BE VERIFIED"}

                  </div>


                  <p>
                    {getVerdictExplanation(item)}
                  </p>

                </div>


                {/* =================================================
                    REVERSED RELATIONSHIP
                    ================================================= */}

                {evidence?.reversed_relationship && (

                  <div className="relationship-warning">

                    <strong>
                      RELATIONSHIP CHECK
                    </strong>

                    <span>
                      The system detected a reversed
                      subject-object relationship between
                      the claim and the evidence.
                    </span>

                  </div>

                )}


                {/* =================================================
                    CONFIDENCE
                    ================================================= */}

                <div className="confidence">

                  <div>

                    <span>
                      Confidence
                    </span>


                    <strong>
                      {formatPercentage(
                        item.confidence
                      )}
                    </strong>

                  </div>


                  <div className="confidence-bar">

                    <div
                      style={{
                        width:
                          typeof item.confidence ===
                          "number"
                            ? `${Math.min(
                                Math.max(
                                  item.confidence *
                                    100,
                                  0
                                ),
                                100
                              )}%`
                            : "0%",
                      }}
                    />

                  </div>

                </div>


                {/* =================================================
                    EVIDENCE
                    ================================================= */}

                {evidence && (

                  <div className="evidence-card">

                    <div className="evidence-heading">
                      BEST EVIDENCE
                    </div>


                    <h4>
                      {evidence.title ||
                        "Evidence Source"}
                    </h4>


                    {evidence.url && (

                      <a
                        href={evidence.url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        Open Evidence Source →
                      </a>

                    )}


                    <p className="evidence-passage">
                      {evidence.relevant_passage ||
                        evidence.content ||
                        "No evidence passage available."}
                    </p>


                    {/* =================================================
                        CORE METRICS
                        ================================================= */}

                    <div className="metrics-grid">

                      <div className="metric">

                        <span>
                          Semantic Similarity
                        </span>

                        <strong>
                          {typeof evidence.semantic_similarity ===
                          "number"
                            ? evidence.semantic_similarity.toFixed(
                                4
                              )
                            : "N/A"}
                        </strong>

                      </div>


                      <div className="metric">

                        <span>
                          NLI Confidence
                        </span>

                        <strong>
                          {typeof evidence.nli_confidence ===
                          "number"
                            ? evidence.nli_confidence.toFixed(
                                4
                              )
                            : "N/A"}
                        </strong>

                      </div>


                      <div className="metric">

                        <span>
                          Source Reliability
                        </span>

                        <strong>
                          {typeof evidence.source_reliability ===
                          "number"
                            ? evidence.source_reliability.toFixed(
                                2
                              )
                            : "N/A"}
                        </strong>

                      </div>


                      <div className="metric">

                        <span>
                          Evidence Score
                        </span>

                        <strong>
                          {typeof evidence.evidence_score ===
                          "number"
                            ? evidence.evidence_score.toFixed(
                                4
                              )
                            : "N/A"}
                        </strong>

                      </div>


                      <div className="metric">

                        <span>
                          Verification Score
                        </span>

                        <strong>
                          {typeof evidence.verification_score ===
                          "number"
                            ? evidence.verification_score.toFixed(
                                4
                              )
                            : "N/A"}
                        </strong>

                      </div>


                      <div className="metric">

                        <span>
                          Source Tier
                        </span>

                        <strong>
                          {typeof evidence.source_tier ===
                          "number"
                            ? evidence.source_tier
                            : "N/A"}
                        </strong>

                      </div>

                    </div>


                    {/* =================================================
                        NLI ANALYSIS
                        ================================================= */}

                    <div className="nli-analysis">

                      <div className="evidence-heading">
                        NLI ANALYSIS
                      </div>


                      <div className="nli-grid">

                        <div className="nli-item">

                          <span>
                            Entailment
                          </span>

                          <strong>
                            {formatPercentage(
                              evidence.entailment_score
                            )}
                          </strong>

                        </div>


                        <div className="nli-item">

                          <span>
                            Contradiction
                          </span>

                          <strong>
                            {formatPercentage(
                              evidence.contradiction_score
                            )}
                          </strong>

                        </div>


                        <div className="nli-item">

                          <span>
                            Neutral
                          </span>

                          <strong>
                            {formatPercentage(
                              evidence.neutral_score
                            )}
                          </strong>

                        </div>

                      </div>


                      <div className="nli-label-row">

                        <span>
                          NLI Label
                        </span>

                        <strong>
                          {evidence.nli_label
                            ? evidence.nli_label.toUpperCase()
                            : "N/A"}
                        </strong>

                      </div>

                    </div>

                  </div>

                )}

              </article>

            );

          }
        )}

      </div>

    </section>

  )}

</main>


);
}

/* ==========================================================
MAIN APP
========================================================== */

function App() {

const [
backendConnected,
setBackendConnected,
] = useState(false);

const [
backendChecking,
setBackendChecking,
] = useState(true);

/* ========================================================
BACKEND HEALTH CHECK
======================================================== */

useEffect(() => {


let mounted = true;


const checkBackend = async () => {

  try {

    const res = await fetch(
      "http://127.0.0.1:8000/health"
    );


    if (!res.ok) {

      throw new Error(
        "Backend unavailable"
      );

    }


    const data = await res.json();


    if (mounted) {

      setBackendConnected(
        data.status === "healthy"
      );

    }

  } catch (err) {

    console.error(
      "Backend connection failed:",
      err
    );

    if (mounted) {
      setBackendConnected(false);
    }

  } finally {

    if (mounted) {
      setBackendChecking(false);
    }

  }

};


// Initial check

checkBackend();


// Repeat every 5 seconds

const intervalId = setInterval(
  checkBackend,
  5000
);


return () => {

  mounted = false;

  clearInterval(intervalId);

};


}, []);

/* ========================================================
APP ROUTES
======================================================== */

return (


<BrowserRouter>

  <Layout
    backendConnected={
      backendConnected
    }
    backendChecking={
      backendChecking
    }
  >

    <Routes>

      <Route
        path="/dashboard"
        element={
          <Dashboard />
        }
      />


      <Route
        path="/"
        element={
          <FactCheck
            backendConnected={
              backendConnected
            }
            backendChecking={
              backendChecking
            }
            setBackendConnected={
              setBackendConnected
            }
          />
        }
      />


      <Route
        path="/history"
        element={
          <History />
        }
      />


      <Route
        path="/history/:analysisId"
        element={
          <AnalysisDetails />
        }
      />

    </Routes>

  </Layout>

</BrowserRouter>


);
}

export default App;
