import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

function AnalysisDetails() {
  const { analysisId } = useParams();

  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    const fetchAnalysis = async () => {
      if (!analysisId) {
        if (!cancelled) {
          setError("Invalid analysis ID.");
          setLoading(false);
        }
        return;
      }

      try {
        const res = await fetch(
          `http://127.0.0.1:8000/api/history/${analysisId}`
        );

        if (!res.ok) {
          throw new Error(`Server error: ${res.status}`);
        }

        const data = await res.json();

        if (!cancelled) {
          setAnalysis(data);
          setError("");
        }
      } catch (err) {
        console.error("Analysis details error:", err);

        if (!cancelled) {
          setError(
            "Unable to load analysis details. Make sure the VeritasAI backend is running."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchAnalysis();

    return () => {
      cancelled = true;
    };
  }, [analysisId]);

  /* =====================================================
     STATUS CLASS
     ===================================================== */

  const getStatusClass = (status) => {
    if (status === "SUPPORTED") {
      return "supported";
    }

    if (status === "CONTRADICTED") {
      return "contradicted";
    }

    if (status === "PARTIALLY_SUPPORTED") {
      return "partially-supported";
    }

    return "insufficient";
  };

  /* =====================================================
     STATUS LABEL
     ===================================================== */

  const getStatusLabel = (status) => {
    if (status === "PARTIALLY_SUPPORTED") {
      return "PARTIALLY SUPPORTED";
    }

    if (status === "INSUFFICIENT_EVIDENCE") {
      return "INSUFFICIENT EVIDENCE";
    }

    return status || "UNKNOWN";
  };

  /* =====================================================
     DATE
     ===================================================== */

  const formatDate = (date) => {
    if (!date) {
      return "Unknown date";
    }

    return new Date(date).toLocaleString("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    });
  };

  /* =====================================================
     PERCENTAGE
     ===================================================== */

  const formatPercentage = (value) => {
    if (typeof value !== "number") {
      return "N/A";
    }

    return `${(value * 100).toFixed(1)}%`;
  };

  /* =====================================================
     SCORE
     ===================================================== */

  const formatScore = (value, digits = 4) => {
    if (typeof value !== "number") {
      return "N/A";
    }

    return value.toFixed(digits);
  };

  /* =====================================================
     LOADING
     ===================================================== */

  if (loading) {
    return (
      <main className="main">
        <div className="history-message">
          Loading analysis details...
        </div>
      </main>
    );
  }

  /* =====================================================
     ERROR
     ===================================================== */

  if (error) {
    return (
      <main className="main">
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>

        <Link
          className="back-link"
          to="/history"
        >
          ← Back to History
        </Link>
      </main>
    );
  }

  /* =====================================================
     NO ANALYSIS
     ===================================================== */

  if (!analysis) {
    return (
      <main className="main">
        <div className="history-message">
          Analysis not found.
        </div>

        <Link
          className="back-link"
          to="/history"
        >
          ← Back to History
        </Link>
      </main>
    );
  }

  return (
    <main className="main">

      {/* =================================================
          HEADER
          ================================================= */}

      <section className="hero-section">

        <div className="hero-badge">
          ANALYSIS DETAILS
        </div>

        <h2>
          Verification
          <span> report.</span>
        </h2>

        <p>
          Detailed evidence-based verification results
          for this analysis.
        </p>

      </section>


      {/* =================================================
          BACK BUTTON
          ================================================= */}

      <Link
        to="/history"
        className="back-link"
      >
        ← Back to History
      </Link>


      {/* =================================================
          ANALYSIS OVERVIEW
          ================================================= */}

      <section className="details-overview">

        {/* Overall Status */}

        <div>
          <span className="summary-label">
            OVERALL STATUS
          </span>

          <span
            className={`verdict ${getStatusClass(
              analysis.overall_status
            )}`}
          >
            {getStatusLabel(
              analysis.overall_status
            )}
          </span>
        </div>


        {/* Claims */}

        <div>
          <span className="summary-label">
            CLAIMS DETECTED
          </span>

          <strong>
            {analysis.claim_count || 0}
          </strong>
        </div>


        {/* Date */}

        <div>
          <span className="summary-label">
            ANALYSIS DATE
          </span>

          <strong>
            {formatDate(
              analysis.created_at
            )}
          </strong>
        </div>


        {/* Analysis ID */}

        <div>
          <span className="summary-label">
            ANALYSIS ID
          </span>

          <strong className="analysis-id">
            {analysis.analysis_id}
          </strong>
        </div>

      </section>


      {/* =================================================
          OVERALL EXPLANATION
          ================================================= */}

      {analysis.overall_status === "CONTRADICTED" && (

        <section className="details-card">

          <div className="details-card-heading">
            VERIFICATION SUMMARY
          </div>

          <p className="original-response">
            One or more claims in this AI response were
            contradicted by the available evidence.
          </p>

        </section>

      )}


      {analysis.overall_status === "PARTIALLY_SUPPORTED" && (

        <section className="details-card">

          <div className="details-card-heading">
            VERIFICATION SUMMARY
          </div>

          <p className="original-response">
            The response contains a mixture of supported,
            contradicted, or insufficiently supported claims.
          </p>

        </section>

      )}


      {analysis.overall_status === "SUPPORTED" && (

        <section className="details-card">

          <div className="details-card-heading">
            VERIFICATION SUMMARY
          </div>

          <p className="original-response">
            All detected factual claims were supported by
            the available evidence.
          </p>

        </section>

      )}


      {/* =================================================
          ORIGINAL RESPONSE
          ================================================= */}

      <section className="details-card">

        <div className="details-card-heading">
          ORIGINAL AI RESPONSE
        </div>

        <p className="original-response">
          {analysis.response}
        </p>

      </section>


      {/* =================================================
          CLAIM VERIFICATION
          ================================================= */}

      <section className="details-results">

        <div className="hero-badge">
          CLAIM VERIFICATION
        </div>

        <h2 className="details-title">
          Verified Claims
        </h2>


        <div className="claims-container">

          {analysis.verified_claims?.map(
            (item, index) => {

              const evidence =
                item.best_evidence;

              return (
                <article
                  className="claim-card"
                  key={`${analysis.analysis_id}-${index}`}
                >

                  {/* =================================================
                      CLAIM HEADER
                      ================================================= */}

                  <div className="claim-top">

                    <span className="claim-number">
                      CLAIM {index + 1}
                    </span>

                    <span
                      className={`verdict ${getStatusClass(
                        item.verdict
                      )}`}
                    >
                      {getStatusLabel(
                        item.verdict
                      )}
                    </span>

                  </div>


                  {/* =================================================
                      CLAIM TEXT
                      ================================================= */}

                  <h3 className="claim-text">
                    "{item.claim}"
                  </h3>


                  {/* =================================================
                      CONTRADICTION EXPLANATION
                      ================================================= */}

                  {item.verdict === "CONTRADICTED" && (

                    <div className="details-card">

                      <div className="details-card-heading">
                        WHY THIS CLAIM WAS CONTRADICTED
                      </div>

                      <p className="original-response">

                        {evidence?.reversed_relationship
                          ? "The evidence indicates the relationship is reversed: the evidence states that the Earth revolves around the Sun, while the claim states that the Sun revolves around the Earth."
                          : "The available evidence contradicts the factual relationship stated in this claim."}

                      </p>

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

                  {evidence ? (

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
                          {evidence.url}
                        </a>

                      )}


                      <p className="evidence-passage">
                        {evidence.relevant_passage ||
                          evidence.content ||
                          "No evidence passage available."}
                      </p>


                      {/* =================================================
                          SOURCE INFORMATION
                          ================================================= */}

                      <div className="metrics-grid">

                        <div className="metric">

                          <span>
                            Semantic Similarity
                          </span>

                          <strong>
                            {formatScore(
                              evidence.semantic_similarity
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            NLI Confidence
                          </span>

                          <strong>
                            {formatScore(
                              evidence.nli_confidence
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            Source Reliability
                          </span>

                          <strong>
                            {formatScore(
                              evidence.source_reliability,
                              2
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            Evidence Score
                          </span>

                          <strong>
                            {formatScore(
                              evidence.evidence_score
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            Verification Score
                          </span>

                          <strong>
                            {formatScore(
                              evidence.verification_score
                            )}
                          </strong>

                        </div>


                        <div className="metric">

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


                      {/* =================================================
                          NLI BREAKDOWN
                          ================================================= */}

                      <div className="metrics-grid">

                        <div className="metric">

                          <span>
                            Entailment
                          </span>

                          <strong>
                            {formatPercentage(
                              evidence.entailment_score
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            Contradiction
                          </span>

                          <strong>
                            {formatPercentage(
                              evidence.contradiction_score
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            Neutral
                          </span>

                          <strong>
                            {formatPercentage(
                              evidence.neutral_score
                            )}
                          </strong>

                        </div>


                        <div className="metric">

                          <span>
                            Source Tier
                          </span>

                          <strong>
                            {evidence.source_tier ??
                              "N/A"}
                          </strong>

                        </div>

                      </div>


                      {/* =================================================
                          REVERSED RELATIONSHIP
                          ================================================= */}

                      {evidence.reversed_relationship && (

                        <div className="details-card">

                          <div className="details-card-heading">
                            RELATIONSHIP CHECK
                          </div>

                          <p className="original-response">
                            The system detected a reversed
                            subject-object relationship between
                            the claim and the evidence.
                          </p>

                        </div>

                      )}

                    </div>

                  ) : (

                    <div className="history-message">

                      No reliable evidence was available
                      for this claim.

                    </div>

                  )}

                </article>
              );
            }
          )}

        </div>

      </section>


      {/* =================================================
          FOOTER ACTION
          ================================================= */}

      <section className="dashboard-actions">

        <Link
          to="/"
          className="dashboard-action-card"
        >

          <span className="dashboard-action-icon">
            +
          </span>

          <div>

            <h3>
              New Fact Check
            </h3>

            <p>
              Verify another AI-generated response.
            </p>

          </div>

          <span className="dashboard-action-arrow">
            →
          </span>

        </Link>


        <Link
          to="/history"
          className="dashboard-action-card"
        >

          <span className="dashboard-action-icon">
            ≡
          </span>

          <div>

            <h3>
              Analysis History
            </h3>

            <p>
              Review previous verification results.
            </p>

          </div>

          <span className="dashboard-action-arrow">
            →
          </span>

        </Link>

      </section>

    </main>
  );
}

export default AnalysisDetails;
