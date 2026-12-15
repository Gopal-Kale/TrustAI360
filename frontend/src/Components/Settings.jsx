
import { useTranslation } from "react-i18next";
import { useAuth } from "../context/useAuth";
import "./Settings.css";

export default function Settings() {
  const { t, i18n } = useTranslation();
  const { user, profile, logout } = useAuth();

  const currentLanguage = i18n.resolvedLanguage || "en";

  const handleLanguageChange = async (event) => {
    try {
      await i18n.changeLanguage(event.target.value);
    } catch (error) {
      console.error("Language change failed:", error);
    }
  };

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error("Logout failed:", error);
    }
  };

  return (
    <div className="settings-page">
      <div className="settings-header">
        <div>
          <span className="settings-eyebrow">
            {t("settings.eyebrow")}
          </span>
          <h1>{t("settings.title")}</h1>
          <p>{t("settings.description")}</p>
        </div>
      </div>

      {/* ACCOUNT INFORMATION */}
      <section className="settings-card">
        <div className="settings-card-heading">
          <div className="settings-icon blue">{"\u{1F464}"}</div>
          <div>
            <h2>{t("settings.account.title")}</h2>
            <p>{t("settings.account.description")}</p>
          </div>
        </div>

        <div className="settings-profile">
          <div className="settings-avatar">
            {(profile?.display_name || user?.email || "U")
              .slice(0, 2)
              .toUpperCase()}
          </div>

          <div>
            <h3>{profile?.display_name || t("settings.account.user")}</h3>
            <p>{user?.email || t("settings.common.notAvailable")}</p>
          </div>
        </div>

        <div className="settings-info-grid">
          <div className="settings-info-item">
            <span>{t("settings.account.displayName")}</span>
            <strong>
              {profile?.display_name || t("settings.common.notAvailable")}
            </strong>
          </div>

          <div className="settings-info-item">
            <span>{t("settings.account.email")}</span>
            <strong>
              {user?.email || t("settings.common.notAvailable")}
            </strong>
          </div>

          <div className="settings-info-item">
            <span>{t("settings.account.role")}</span>
            <strong>
              {profile?.role || t("settings.account.user")}
            </strong>
          </div>

          <div className="settings-info-item">
            <span>{t("settings.account.status")}</span>
            <strong className="settings-status">
              <span></span>
              {t("settings.account.authenticated")}
            </strong>
          </div>
        </div>
      </section>

      {/* LANGUAGE PREFERENCES */}
      <section className="settings-card">
        <div className="settings-card-heading">
          <div className="settings-icon purple">{"\u{1F310}"}</div>
          <div>
            <h2>{t("settings.language.title")}</h2>
            <p>{t("settings.language.description")}</p>
          </div>
        </div>

        <div className="settings-language">
          <label htmlFor="settings-language-select">
            {t("settings.language.applicationLanguage")}
          </label>

          <select
            id="settings-language-select"
            value={currentLanguage}
            onChange={handleLanguageChange}
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
            <option value="mr">मराठी</option>
          </select>

          <p>{t("settings.language.helpText")}</p>
        </div>
      </section>

      {/* SESSION INFORMATION */}
      <section className="settings-card">
        <div className="settings-card-heading">
          <div className="settings-icon green">{"\u{1F512}"}</div>
          <div>
            <h2>{t("settings.session.title")}</h2>
            <p>{t("settings.session.description")}</p>
          </div>
        </div>

        <div className="settings-session">
          <div>
            <strong>{t("settings.session.loginSession")}</strong>
            <p>{t("settings.session.signedInMessage")}</p>
          </div>

          <span className="settings-session-badge">
            {t("settings.session.active")}
          </span>
        </div>

        <button
          type="button"
          className="settings-logout-btn"
          onClick={handleLogout}
        >
          {t("settings.session.signOut")}
        </button>
      </section>

      <footer className="settings-footer">
        {t("settings.footer")}
      </footer>
    </div>
  );
}
