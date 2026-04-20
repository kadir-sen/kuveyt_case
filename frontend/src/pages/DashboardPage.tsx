import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api } from "../api/client";
import { StatCard } from "../components/StatCard";
import { DashboardSummary } from "../types";
import { localizeValue } from "../utils/i18n";

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    api
      .getDashboard()
      .then(setSummary)
      .catch((err: Error) => setError(err.message));
  }, []);

  if (error) {
    return <div className="page-panel">Panel yüklenemedi: {error}</div>;
  }

  if (!summary) {
    return <div className="page-panel">Panel yükleniyor...</div>;
  }

  return (
    <div className="page-stack">
      <section className="hero-panel">
        <div>
          <p className="eyebrow">Vaka çalışması paneli</p>
          <h2>YZ ve analitik teslimatı için yeniden kullanım zekası</h2>
          <p>
            Mevcut çözümleri görün, yeni talepleri en yakın çözüme yönlendirin ve genişletme ya da yeni geliştirme kararını açık biçimde verin.
          </p>
        </div>
        <Link to="/new-request" className="primary-button">
          Yeni talep oluştur
        </Link>
      </section>

      <section className="stats-grid">
        <StatCard label="Çözümler" value={summary.total_solutions} helper="Kayıtlı YZ ve analitik yetkinlikleri" />
        <StatCard label="Talepler" value={summary.total_requests} helper="Takip edilen talep kayıtları" />
        <StatCard label="Kabul" value={summary.accepted_matches} helper="Mevcut bir çözüme bağlanan talepler" />
        <StatCard label="Ret" value={summary.rejected_matches} helper="Açık boşluk analizine giden talepler" />
      </section>

      <section className="two-column">
        <div className="page-panel">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Vektör erişimi</p>
              <h3>Anlamsal katman durumu</h3>
            </div>
          </div>
          <div className="domain-list">
            <div className="domain-row">
              <span>Erişim kaynağı</span>
              <strong>{localizeValue(summary.vector_index_status)}</strong>
            </div>
            <div className="domain-row">
              <span>İndekslenen çözümler</span>
              <strong>{summary.total_solutions}</strong>
            </div>
          </div>
        </div>

        <div className="page-panel">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Yönlendirme sinyali</p>
              <h3>Talep sonuçları</h3>
            </div>
          </div>
          <div className="metric-list">
            <div className="metric-row">
              <span>Yeni geliştirme adayları</span>
              <strong>{summary.new_development_candidates}</strong>
            </div>
            <div className="metric-row">
              <span>Kabul edilen eşleşmeler</span>
              <strong>{summary.accepted_matches}</strong>
            </div>
            <div className="metric-row">
              <span>Reddedilen eşleşmeler</span>
              <strong>{summary.rejected_matches}</strong>
            </div>
          </div>
        </div>
      </section>

      <section className="page-panel">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Son talepler</p>
            <h3>En güncel talep hareketleri</h3>
          </div>
        </div>
        <div className="request-table">
          {summary.recent_requests.map((request) => (
            <Link to={`/requests/${request.id}`} key={request.id} className="request-row">
              <div>
                <strong>{request.request_title}</strong>
                <span>{request.department_or_domain}</span>
              </div>
              <div>
                <span>{localizeValue(request.status)}</span>
                <strong>{request.latest_decision_outcome ? localizeValue(request.latest_decision_outcome) : "Öneri bekleniyor"}</strong>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
