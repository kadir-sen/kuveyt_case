import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";

import { api } from "../api/client";
import { ScoreBreakdown } from "../components/ScoreBreakdown";
import { SolutionCard } from "../components/SolutionCard";
import { GapAnalysis, RequestDetailResponse } from "../types";
import { toTagString } from "../utils/format";
import { localizeValue } from "../utils/i18n";

export function RequestDetailPage() {
  const { requestId } = useParams();
  const [detail, setDetail] = useState<RequestDetailResponse | null>(null);
  const [error, setError] = useState("");
  const [feedbackNotes, setFeedbackNotes] = useState("");
  const [missingCapability, setMissingCapability] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (!requestId) {
      return;
    }
    api
      .getRequestDetail(Number(requestId))
      .then(setDetail)
      .catch((err: Error) => setError(err.message));
  }, [requestId]);

  const primaryRun = detail?.primary_run;
  const secondaryRun = detail?.secondary_run;
  const primaryRecommendation = primaryRun?.candidates[0];
  const latestFeedback = detail?.feedback_events[0];
  const canRespond = Boolean(primaryRecommendation && !latestFeedback);

  const recommendationHeadline = useMemo(() => {
    if (!primaryRecommendation) {
      return "Henüz bir öneri çalıştırması üretilmedi.";
    }
    return `${primaryRecommendation.solution.solution_name}, şu anda en uygun yeniden kullanılabilir çözüm olarak öne çıkıyor.`;
  }, [primaryRecommendation]);

  async function acceptRecommendation() {
    if (!detail || !primaryRecommendation || !primaryRun) {
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await api.acceptFeedback({
        request_id: detail.request.id,
        recommendation_run_id: primaryRun.id,
        recommendation_candidate_id: primaryRecommendation.id,
        feedback_notes: feedbackNotes,
      });
      const refreshed = await api.getRequestDetail(detail.request.id);
      setDetail(refreshed);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Öneri kabul edilemedi");
    } finally {
      setSubmitting(false);
    }
  }

  async function rejectRecommendation() {
    if (!detail || !primaryRecommendation || !primaryRun) {
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await api.rejectFeedback({
        request_id: detail.request.id,
        recommendation_run_id: primaryRun.id,
        recommendation_candidate_id: primaryRecommendation.id,
        missing_capability_text: missingCapability,
        feedback_notes: feedbackNotes,
      });
      const refreshed = await api.getRequestDetail(detail.request.id);
      setDetail(refreshed);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Öneri reddedilemedi");
    } finally {
      setSubmitting(false);
    }
  }

  if (error && !detail) {
    return <div className="page-panel">Talep yüklenemedi: {error}</div>;
  }

  if (!detail) {
    return <div className="page-panel">Talep analizi yükleniyor...</div>;
  }

  return (
    <div className="page-stack">
      <section className="hero-panel">
        <div>
          <p className="eyebrow">Talep değerlendirmesi</p>
          <h2>{detail.request.request_title}</h2>
          <p>{detail.request.request_description}</p>
        </div>
        <div className="hero-metadata">
          <span>{detail.request.department_or_domain}</span>
          <span>{localizeValue(detail.request.deployment_preference)}</span>
          <span>{localizeValue(detail.request.sensitivity_requirement)}</span>
          <span>{localizeValue(detail.request.status)}</span>
        </div>
      </section>

      <section className="two-column">
        <div className="page-panel">
          <p className="eyebrow">Talep profili</p>
          <h3>Normalize edilmiş girişler</h3>
          <p>Beklenen çıktı: {detail.request.expected_output}</p>
          <p>Veri kaynakları: {toTagString(detail.request.input_data_sources)}</p>
          <p>İş hedefi: {detail.request.business_objective || "Belirtilmedi"}</p>
          <p>Profil metni: {detail.request.request_profile_text}</p>
        </div>

        <div className="page-panel">
          <p className="eyebrow">Karar durumu</p>
          <h3>{recommendationHeadline}</h3>
          <p>
            SQLite; talebi, çalıştırma geçmişini, skor kırılımını, geri bildirimi ve talep-çözüm bağlantılarını tutar. Anlamsal erişim katmanı ise yeniden sıralama için aday kümesini sağlar.
          </p>
          {detail.request.latest_decision_outcome ? (
            <p>Güncel önerilen aksiyon: {localizeValue(detail.request.latest_decision_outcome)}</p>
          ) : null}
        </div>
      </section>

      {primaryRun ? (
        <section className="page-panel">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Birinci tur öneri</p>
              <h3>Birincil çalıştırma adayları</h3>
            </div>
          </div>
          <div className="recommendation-grid">
            {primaryRun.candidates.map((candidate) => (
              <SolutionCard key={candidate.id} solution={candidate.solution} recommendation={candidate} />
            ))}
          </div>
        </section>
      ) : null}

      {primaryRecommendation ? <ScoreBreakdown candidate={primaryRecommendation} /> : null}

      {canRespond ? (
        <section className="page-panel">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Geri bildirim döngüsü</p>
              <h3>Birincil öneriyi kabul edin veya reddedin</h3>
            </div>
          </div>

          <div className="request-form compact">
            <label className="full-width">
              İsteğe bağlı notlar
              <textarea rows={3} value={feedbackNotes} onChange={(event) => setFeedbackNotes(event.target.value)} />
            </label>
            <label className="full-width">
              Eksik yetkinlik
              <textarea
                rows={3}
                value={missingCapability}
                onChange={(event) => setMissingCapability(event.target.value)}
                placeholder="Öneri yeterli değilse eksik yetkinliği açıkça tanımlayın"
              />
            </label>
            {error ? <div className="inline-error full-width">{error}</div> : null}
            <div className="form-actions full-width">
              <button className="primary-button" type="button" disabled={submitting} onClick={acceptRecommendation}>
                Kabul et ve talebi bağla
              </button>
              <button
                className="secondary-button"
                type="button"
                disabled={submitting || missingCapability.trim().length < 8}
                onClick={rejectRecommendation}
              >
                Reddet ve ikinci tur aramayı çalıştır
              </button>
            </div>
          </div>
        </section>
      ) : null}

      {latestFeedback ? (
        <section className="page-panel">
          <p className="eyebrow">Son geri bildirim</p>
          <h3>{localizeValue(latestFeedback.feedback_type)}</h3>
          <p>{latestFeedback.feedback_notes || latestFeedback.missing_capability_text || "Ek not kaydedilmedi."}</p>
        </section>
      ) : null}

      {detail.gap_analysis ? <GapAnalysisPanel gapAnalysis={detail.gap_analysis} /> : null}

      {secondaryRun ? (
        <section className="page-panel">
          <div className="section-heading">
            <div>
              <p className="eyebrow">İkinci tur öneri</p>
              <h3>Eksik yetkinlik arama sonuçları</h3>
            </div>
          </div>
          <div className="recommendation-grid">
            {secondaryRun.candidates.map((candidate) => (
              <SolutionCard key={candidate.id} solution={candidate.solution} recommendation={candidate} />
            ))}
          </div>
        </section>
      ) : null}

      {secondaryRun?.candidates[0] ? <ScoreBreakdown candidate={secondaryRun.candidates[0]} /> : null}

      {detail.request_solution_links.length ? (
        <section className="page-panel">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Bağlı çözümler</p>
              <h3>Yeniden kullanım ve iş birliği geçmişi</h3>
            </div>
          </div>
          <div className="request-table">
            {detail.request_solution_links.map((link) => (
              <div className="request-row" key={link.id}>
                <div>
                  <strong>{link.solution.solution_name}</strong>
                  <span>{link.solution.owner_team}</span>
                </div>
                <div>
                  <span>{localizeValue(link.relation_type)}</span>
                  <strong>{link.notes || "Not yok"}</strong>
                </div>
              </div>
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
}

function GapAnalysisPanel({ gapAnalysis }: { gapAnalysis: GapAnalysis }) {
  return (
    <section className="page-panel">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Boşluk analizi</p>
          <h3>{localizeValue(gapAnalysis.recommended_action)}</h3>
        </div>
      </div>
      <p>{gapAnalysis.rationale}</p>
      <div className="tag-list">
        <span className="tag-chip">{gapAnalysis.missing_capability_text}</span>
        {gapAnalysis.complementary_solution_ids.map((item) => (
          <span className="tag-chip" key={item}>
            Tamamlayıcı çözüm #{item}
          </span>
        ))}
      </div>
      {gapAnalysis.collaboration_recommended ? <p>Bu eksik yetkinlik için ekipler arası iş birliği öneriliyor.</p> : null}
      {gapAnalysis.new_development_candidate ? <p>Yeterli kapsama bulunamadığı için yeni geliştirme öneriliyor.</p> : null}
    </section>
  );
}
