import { RecommendationCandidate } from "../types";
import { formatScore } from "../utils/format";
import { localizeValue } from "../utils/i18n";
import { ScoreBar } from "./ScoreBar";

type ScoreBreakdownProps = {
  candidate: RecommendationCandidate;
};

const weightLabels: Array<{ key: keyof RecommendationCandidate["score_breakdown"]; label: string; weight: string }> = [
  { key: "semantic_similarity", label: "Anlamsal benzerlik", weight: "55%" },
  { key: "output_compatibility", label: "Çıktı uyumu", weight: "10%" },
  { key: "data_source_overlap", label: "Veri kaynağı örtüşmesi", weight: "10%" },
  { key: "deployment_fit", label: "Kurulum uyumu", weight: "10%" },
  { key: "sensitivity_fit", label: "Hassasiyet uyumu", weight: "10%" },
  { key: "department_fit", label: "Departman uyumu", weight: "5%" },
];

export function ScoreBreakdown({ candidate }: ScoreBreakdownProps) {
  return (
    <section className="page-panel">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Skor kırılımı</p>
          <h3>{candidate.solution.solution_name}</h3>
        </div>
        <div className="hero-metadata">
          <span>{localizeValue(candidate.decision_hint)}</span>
          <span>{formatScore(candidate.final_score)} nihai skor</span>
        </div>
      </div>

      <div className="breakdown-list">
        {weightLabels.map((item) => (
          <div key={item.key} className="breakdown-item">
            <div className="decision-line">
              <strong>{item.label}</strong>
              <span>{item.weight}</span>
            </div>
            <ScoreBar label={item.label} value={candidate.score_breakdown[item.key] ?? 0} />
          </div>
        ))}
      </div>
    </section>
  );
}
