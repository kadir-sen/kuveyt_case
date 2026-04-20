import { NavLink, Outlet } from "react-router-dom";

const navItems = [
  { to: "/", label: "Panel" },
  { to: "/inventory", label: "Çözüm Envanteri" },
  { to: "/new-request", label: "Yeni Talep" },
];

export function Layout() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">Bankacılık YZ Laboratuvarı</p>
          <h1>YZ Çözüm Talep ve Yeniden Kullanım Platformu</h1>
          <p className="sidebar-copy">
            Önce mevcut envanteri yeniden kullan, sonra genişlet, yalnızca boşluk netleştiğinde yeni geliştirmeye git.
          </p>
        </div>

        <nav className="nav-list">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `nav-item ${isActive ? "active" : ""}`}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-panel">
          <span className="panel-kicker">Demo odağı</span>
          <p>Genel model araması yerine görünür yeniden kullanım mantığı, açıklanabilir eşleştirme ve boşluk odaklı yönlendirme.</p>
        </div>
      </aside>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
