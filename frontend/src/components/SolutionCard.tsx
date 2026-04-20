import { ReactNode } from "react";

import { RecommendationCandidate, Solution } from "../types";
import { formatScore, toTagString } from "../utils/format";
import { localizeValue } from "../utils/i18n";
import { ScoreBar } from "./ScoreBar";

type SolutionCardProps = {
  solution: Solution;
  recommendation?: RecommendationCandidate;
  selected?: boolean;
  onSelect?: () => void;
  actions?: ReactNode;
};

export function SolutionCard({
  solution,
  recommendation,
  selected = false,
  onSelect,
  actions,
}: SolutionCardProps) {
  return (
    <article className={`solution-card ${selected ? "selected" : ""}`} onClick={onSelect}>
      <div className="solution-card-header">
        <div>
          <p className="eyebrow">{localizeValue(solution.solution_type)}</p>
          <h3>{solution.solution_name}</h3>
        </div>
        <span className={`status-pill ${solution.status}`}>{localizeValue(solution.status)}</span>
      </div>

      <p className="solution-problem">{solution.business_problem_solved}</p>

      <div className="meta-grid">
        <div>
          <span>Alan</span>
          <strong>{solution.usage_domain_or_department}</strong>
        </div>
        <div>
          <span>Sorumlu</span>
          <strong>{solution.owner_team}</strong>
        </div>
        <div>
          <span>Kurulum</span>
          <strong>{localizeValue(solution.deployment_type)}</strong>
        </div>
        <div>
          <span>Hassasiyet</span>
          <strong>{localizeValue(solution.regulation_or_data_sensitivity)}</strong>
        </div>
      </div>

      {recommendation ? (
        <div className="recommendation-block">
          <div className="decision-line">
            <strong>{localizeValue(recommendation.decision_hint)}</strong>
            <span>{formatScore(recommendation.final_score)} genel uyum</span>
          </div>
          <p>{recommendation.explanation}</p>
          <ScoreBar label="Anlamsal uyum" value={recommendation.semantic_similarity} />
          <ScoreBar label="Çıktı uyumu" value={recommendation.output_compatibility} />
          <ScoreBar label="Veri örtüşmesi" value={recommendation.data_source_overlap} />
        </div>
      ) : null}

      <div className="tag-row">{toTagString(solution.input_data_sources.slice(0, 4))}</div>
      {actions}
    </article>
  );
}
