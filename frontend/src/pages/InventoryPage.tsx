import { useEffect, useMemo, useState } from "react";

import { api } from "../api/client";
import { SolutionCard } from "../components/SolutionCard";
import { Solution } from "../types";
import { toTagString } from "../utils/format";
import { formatDateTime, localizeValue } from "../utils/i18n";

export function InventoryPage() {
  const [search, setSearch] = useState("");
  const [solutions, setSolutions] = useState<Solution[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [reindexMessage, setReindexMessage] = useState("");
  const [reindexing, setReindexing] = useState(false);

  useEffect(() => {
    api
      .getSolutions(search)
      .then((items) => {
        setSolutions(items);
        setSelectedId((current) => current ?? items[0]?.id ?? null);
      })
      .catch((err: Error) => setError(err.message));
  }, [search]);

  const selectedSolution = useMemo(
    () => solutions.find((solution) => solution.id === selectedId) ?? null,
    [selectedId, solutions],
  );

  async function handleReindex() {
    setReindexing(true);
    setError("");
      setReindexMessage("");
    try {
      const result = await api.reindexSolutions();
      setReindexMessage(
        `${result.indexed_solution_count} çözüm, ${result.collection} koleksiyonuna ${localizeValue(result.retrieval_source)} üzerinden yeniden indekslendi.`,
      );
      const refreshed = await api.getSolutions(search);
      setSolutions(refreshed);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Çözümler yeniden indekslenemedi");
    } finally {
      setReindexing(false);
    }
  }

  return (
    <div className="page-stack">
      <section className="page-panel">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Çözüm envanteri</p>
            <h2>Yeniden kullanılabilir yetkinlik kartları</h2>
          </div>
          <input
            className="search-input"
            placeholder="Çözüm, ekip, tip veya iş problemi ile ara"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>
        <div className="toolbar-row">
          <button className="secondary-button" type="button" disabled={reindexing} onClick={handleReindex}>
            {reindexing ? "Yeniden indeksleniyor..." : "Çözüm vektörlerini yeniden indeksle"}
          </button>
          {reindexMessage ? <span className="toolbar-message">{reindexMessage}</span> : null}
        </div>
        {error ? <div className="inline-error">{error}</div> : null}
      </section>

      <section className="inventory-layout">
        <div className="inventory-list">
          {solutions.map((solution) => (
            <SolutionCard
              key={solution.id}
              solution={solution}
              selected={selectedId === solution.id}
              onSelect={() => setSelectedId(solution.id)}
            />
          ))}
        </div>

        <aside className="detail-panel">
          {selectedSolution ? (
            <>
              <div className="section-heading">
                <div>
                  <p className="eyebrow">{localizeValue(selectedSolution.solution_type)}</p>
                  <h3>{selectedSolution.solution_name}</h3>
                </div>
                <span className={`status-pill ${selectedSolution.status}`}>{localizeValue(selectedSolution.status)}</span>
              </div>

              <div className="detail-section">
                <h4>İş uyumu</h4>
                <p>{selectedSolution.business_problem_solved}</p>
              </div>

              <div className="detail-section">
                <h4>Temel bilgiler</h4>
                <div className="meta-grid">
                  <div>
                    <span>Kullanım alanı</span>
                    <strong>{selectedSolution.usage_domain_or_department}</strong>
                  </div>
                  <div>
                    <span>Sorumlu ekip</span>
                    <strong>{selectedSolution.owner_team}</strong>
                  </div>
                  <div>
                    <span>Çıktı tipi</span>
                    <strong>{selectedSolution.output_type}</strong>
                  </div>
                  <div>
                    <span>Kurulum</span>
                    <strong>{localizeValue(selectedSolution.deployment_type)}</strong>
                  </div>
                </div>
              </div>

              <div className="detail-section">
                <h4>İş birliği ve veri kaynakları</h4>
                <p>İş birliği yapan ekipler: {toTagString(selectedSolution.collaborating_teams)}</p>
                <p>Girdiler: {toTagString(selectedSolution.input_data_sources)}</p>
                <p>Bağlı sistemler: {toTagString(selectedSolution.databases_or_systems_connected)}</p>
              </div>

              <div className="detail-section">
                <h4>Metrikler ve yeniden kullanım kanıtı</h4>
                <p>Başarı metrikleri: {toTagString(selectedSolution.success_metrics)}</p>
                <p>Aktif kullanım senaryoları: {toTagString(selectedSolution.active_use_cases)}</p>
                <p>Geçmişte hizmet verilen talepler: {toTagString(selectedSolution.historical_requests_served)}</p>
              </div>

              <div className="detail-section">
                <h4>Teknik yığın</h4>
                <p>{toTagString(selectedSolution.technical_stack)}</p>
                <p>Dış servisler: {toTagString(selectedSolution.external_services_used) || "Yok"}</p>
              </div>

              <div className="detail-section">
                <h4>Eşleştirme profili ve vektör durumu</h4>
                <p>Vektör senkron durumu: {localizeValue(selectedSolution.vector_sync_status)}</p>
                <p>
                  Son indeksleme: {formatDateTime(selectedSolution.vector_last_indexed_at)}
                </p>
                <p>{selectedSolution.matching_profile_text}</p>
              </div>
            </>
          ) : (
            <div className="page-panel">Tam yeniden kullanılabilir yetkinlik kartını görmek için bir çözüm seçin.</div>
          )}
        </aside>
      </section>
    </div>
  );
}
