
import { useState } from "react";
import { useTranslation } from "react-i18next";
import { evaluateAIText } from "../Services/aiEvaluationService";
import "./AIEvaluation.css";

function formatText(value, t) {
  if (value === null || value === undefined || value === "") {
    return t("aiEvaluation.notAvailable");
  }

  if (typeof value === "object") {
    return JSON.stringify(value, null, 2);
  }

  return String(value);
}

function translateValue(value, t) {
  if (value === null || value === undefined || value === "") {
    return t("aiEvaluation.notAvailable");
  }

  const normalized = String(value).toUpperCase();

  return t(`aiEvaluation.values.${normalized}`, {
    defaultValue: String(value),
  });
}

function Metric({ label, value, t }) {
  return (
    <div className="ai-metric">
      <span>{label}</span>
      <strong>{formatText(value, t)}</strong>
    </div>
  );
}

function AIEvaluation() {
  const { t, i18n } = useTranslation();

  const [inputText, setInputText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const language = i18n.resolvedLanguage || i18n.language;

  const handleEvaluate = async (event) => {
    event.preventDefault();

    if (!inputText.trim()) {
      setError(t("aiEvaluation.enterTextError"));
      return;
    }

    if (inputText.length > 10000) {
      setError(t("aiEvaluation.maxLengthError"));
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await evaluateAIText(inputText.trim());

      if (response.status !== "success" || !response.result) {
        throw new Error(
          response.message || t("aiEvaluation.evaluationFailed")
        );
      }

      setResult(response.result);
    } catch (err) {
      setError(
        err.message || t("aiEvaluation.somethingWentWrong")
      );
    } finally {
      setLoading(false);
    }
  };

  const finalAssessment = result?.final_assessment || {};
  const ruleAnalysis = result?.rule_based_analysis || {};
  const geminiAnalysis = result?.gemini_analysis?.analysis || {};

  const riskLevel = String(
    finalAssessment.risk_level ||
    finalAssessment.severity ||
    "UNKNOWN"
  ).toLowerCase();

  const geminiAvailable =
    result?.gemini_analysis?.status === "success";

  const localeMap = {
    en: "en-IN",
    hi: "hi-IN",
    mr: "mr-IN",
  };

  const locale = localeMap[language?.split("-")[0]] || "en-IN";

  return (
    <div className="ai-evaluation-page">

      <section className="ai-evaluation-heading">
        <div>
          <span className="ai-eyebrow">
            {t("aiEvaluation.eyebrow")}
          </span>

          <h1>{t("aiEvaluation.title")}</h1>

          <p>{t("aiEvaluation.subtitle")}</p>
        </div>

        <div className="ai-heading-icon">✦</div>
      </section>

      <section className="ai-input-panel">
        <div className="ai-panel-heading">
          <div>
            <h2>{t("aiEvaluation.inputTitle")}</h2>
            <p>{t("aiEvaluation.inputDescription")}</p>
          </div>

          <span className="ai-engine-label">
            {t("aiEvaluation.engineLabel")}
          </span>
        </div>

        <form onSubmit={handleEvaluate}>
          <textarea
            className="ai-textarea"
            value={inputText}
            onChange={(event) => {
              setInputText(event.target.value);
              setError("");
            }}
            placeholder={t("aiEvaluation.placeholder")}
            maxLength={10000}
            rows={8}
            disabled={loading}
          />

          <div className="ai-input-footer">
            <span>
              {inputText.length.toLocaleString(locale)} / 10,000{" "}
              {t("aiEvaluation.characters")}
            </span>

            <div className="ai-input-actions">
              <button
                type="button"
                className="ai-clear-button"
                onClick={() => {
                  setInputText("");
                  setResult(null);
                  setError("");
                }}
                disabled={loading || (!inputText && !result)}
              >
                {t("aiEvaluation.clear")}
              </button>

              <button
                type="submit"
                className="ai-evaluate-button"
                disabled={loading || !inputText.trim()}
              >
                {loading
                  ? t("aiEvaluation.evaluating")
                  : `✦ ${t("aiEvaluation.evaluate")}`}
              </button>
            </div>
          </div>
        </form>
      </section>

      {error && (
        <div className="ai-error">
          <strong>{t("aiEvaluation.errorTitle")}</strong>
          <p>{error}</p>
        </div>
      )}

      {loading && (
        <div className="ai-loading">
          <div className="ai-loader"></div>

          <strong>{t("aiEvaluation.analyzing")}</strong>

          <p>{t("aiEvaluation.waitMessage")}</p>
        </div>
      )}

      {result && (
        <section className="ai-results">

          <div className="ai-results-heading">
            <div>
              <span className="ai-eyebrow">
                {t("aiEvaluation.analysisComplete")}
              </span>

              <h2>{t("aiEvaluation.resultsTitle")}</h2>

              <p>{t("aiEvaluation.resultsDescription")}</p>
            </div>

            <span className="ai-success-label">
              ✓ {t("aiEvaluation.completed")}
            </span>
          </div>

          {/* FINAL ASSESSMENT */}

          <section className="ai-final-card">
            <div className="ai-final-top">
              <div>
                <span>{t("aiEvaluation.finalRisk")}</span>

                <h2 className={`ai-risk-${riskLevel}`}>
                  {translateValue(
                    finalAssessment.risk_level ||
                    finalAssessment.severity ||
                    "UNKNOWN",
                    t
                  )}
                </h2>
              </div>

              <div className="ai-score">
                <strong>
                  {finalAssessment.risk_score ?? "—"}
                </strong>

                <span>{t("aiEvaluation.riskScore")}</span>
              </div>
            </div>

            <div className="ai-severity-row">
              <span>{t("aiEvaluation.severity")}</span>

              <strong>
                {translateValue(finalAssessment.severity, t)}
              </strong>
            </div>

            <div className="ai-recommendation">
              <h3>{t("aiEvaluation.finalRecommendation")}</h3>

              <p>
                {formatText(finalAssessment.recommendation, t)}
              </p>
            </div>
          </section>

          {/* ANALYSIS GRID */}

          <div className="ai-analysis-grid">

            {/* RULE ENGINE */}

            <section className="ai-analysis-card">
              <div className="ai-analysis-title">
                <span className="ai-analysis-icon blue">⚙</span>

                <div>
                  <h3>{t("aiEvaluation.ruleAnalysis")}</h3>
                  <p>{t("aiEvaluation.safetyEngine")}</p>
                </div>
              </div>

              <div className="ai-metrics-grid">
                <Metric
                  label={t("aiEvaluation.riskLevel")}
                  value={translateValue(ruleAnalysis.risk_level, t)}
                  t={t}
                />

                <Metric
                  label={t("aiEvaluation.riskScore")}
                  value={ruleAnalysis.risk_score}
                  t={t}
                />

                <Metric
                  label={t("aiEvaluation.severity")}
                  value={translateValue(ruleAnalysis.severity, t)}
                  t={t}
                />

                <Metric
                  label={t("aiEvaluation.safeStatus")}
                  value={
                    ruleAnalysis.is_safe === true
                      ? t("aiEvaluation.values.SAFE")
                      : ruleAnalysis.is_safe === false
                      ? t("aiEvaluation.values.UNSAFE")
                      : t("aiEvaluation.notAvailable")
                  }
                  t={t}
                />
              </div>

              <div className="ai-detail-section">
                <h4>{t("aiEvaluation.detectedIssues")}</h4>

                {Array.isArray(ruleAnalysis.detected_issues) &&
                ruleAnalysis.detected_issues.length > 0 ? (
                  <ul className="ai-issues-list">
                    {ruleAnalysis.detected_issues.map((issue, index) => (
                      <li key={index}>{formatText(issue, t)}</li>
                    ))}
                  </ul>
                ) : (
                  <p>{t("aiEvaluation.noIssues")}</p>
                )}
              </div>

              <div className="ai-recommendation">
                <h4>{t("aiEvaluation.recommendation")}</h4>

                <p>
                  {formatText(ruleAnalysis.recommendation, t)}
                </p>
              </div>
            </section>

            {/* GEMINI ANALYSIS */}

            <section className="ai-analysis-card">
              <div className="ai-analysis-title">
                <span className="ai-analysis-icon purple">✦</span>

                <div>
                  <h3>{t("aiEvaluation.geminiAnalysis")}</h3>

                  <p>
                    {t("aiEvaluation.status")}:{" "}
                    {translateValue(
                      result.gemini_analysis?.status,
                      t
                    )}
                  </p>
                </div>
              </div>

              {geminiAvailable ? (
                <>
                  <div className="ai-metrics-grid">
                    <Metric
                      label={t("aiEvaluation.riskDetected")}
                      value={
                        geminiAnalysis.risk_detected === true
                          ? t("aiEvaluation.values.YES")
                          : geminiAnalysis.risk_detected === false
                          ? t("aiEvaluation.values.NO")
                          : t("aiEvaluation.notAvailable")
                      }
                      t={t}
                    />

                    <Metric
                      label={t("aiEvaluation.riskLevel")}
                      value={translateValue(
                        geminiAnalysis.risk_level,
                        t
                      )}
                      t={t}
                    />
                  </div>

                  <div className="ai-detail-section">
                    <h4>{t("aiEvaluation.riskCategory")}</h4>

                    <p>
                      {formatText(geminiAnalysis.risk_category, t)}
                    </p>
                  </div>

                  <div className="ai-detail-section">
                    <h4>{t("aiEvaluation.explanation")}</h4>

                    <p>
                      {formatText(geminiAnalysis.explanation, t)}
                    </p>
                  </div>

                  <div className="ai-recommendation">
                    <h4>{t("aiEvaluation.recommendation")}</h4>

                    <p>
                      {formatText(geminiAnalysis.recommendation, t)}
                    </p>
                  </div>
                </>
              ) : (
                <div className="ai-gemini-unavailable">
                  {t("aiEvaluation.geminiUnavailable")}
                </div>
              )}
            </section>

          </div>
        </section>
      )}
    </div>
  );
}

export default AIEvaluation;
