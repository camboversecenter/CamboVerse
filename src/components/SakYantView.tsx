import { useEffect, useState } from "react";
import { PRECEPTS, ABOUT, REFERRAL, SAKYANT_CREDENTIAL } from "../sakyant";
import { claimCredential, getIdentity, earnedAchievements } from "../lib/identity";
import { YantraBook, YantraTryOn } from "./SakYantBook";

/**
 * Sak Yant (សាក់យ័ន្ត) the Khmer sacred tattoo. Browse the 22 yantras traced
 * from the Khmer yantra book, try one on your skin with the on-device camera,
 * learn what Sak Yant is, and find your way to a genuine Khmer master to
 * receive a real, blessed one.
 */
type Mode = "book" | "tryon" | "about" | "shops";

export function SakYantView({ onBackToMap }: { onBackToMap: () => void }) {
  const [mode, setMode] = useState<Mode>("book");
  const [earned, setEarned] = useState(false);

  useEffect(() => {
    let live = true;
    (async () => {
      const set = await earnedAchievements(await getIdentity(false));
      if (live) setEarned(set.has(SAKYANT_CREDENTIAL));
    })();
    return () => { live = false; };
  }, []);

  // Reading the "about" panel earns a gentle "learned about Sak Yant" stamp.
  useEffect(() => {
    if (mode === "about" && !earned) {
      setEarned(true);
      claimCredential(SAKYANT_CREDENTIAL, "read:about").catch(() => {});
    }
  }, [mode, earned]);

  const tab = (m: Mode, label: string) => (
    <button className={mode === m ? "sy-tab on" : "sy-tab"} aria-pressed={mode === m} onClick={() => setMode(m)}>{label}</button>
  );

  return (
    <div className="sakyant">
      <div className="sy-scroll">
        <div className="cls-top sy-top">
          <button className="backbtn" onClick={onBackToMap}>← Map</button>
          <span className="cls-title">🪷 Sak Yant · សាក់យ័ន្ត</span>
        </div>

        <div className="sy-tabs">
          {tab("book", "📖 Yantra book")}
          {tab("tryon", "✋ Try on")}
          {tab("about", "ℹ️ About")}
          {tab("shops", "🪡 Get one for real")}
        </div>

        {mode === "book" && <YantraBook />}
        {mode === "tryon" && <YantraTryOn />}

        {mode === "about" && (
          <div className="sy-about">
            {ABOUT.map((a) => (
              <div key={a.title} className="sy-card">
                <div className="sy-info-head"><span className="khmer">{a.khmer}</span> <b>{a.title}</b></div>
                <p className="sy-desc">{a.text}</p>
              </div>
            ))}
            <div className="sy-card sy-precepts">
              <div className="sy-info-head"><span className="khmer">សីលប្រាំ</span> <b>The Five Precepts</b></div>
              <p className="sy-desc">These Buddhist ethical commitments are important to some Sak Yant teachers. A teacher's additional rules may differ:</p>
              <ol className="sy-plist">
                {PRECEPTS.map((p) => (
                  <li key={p.text}><span className="khmer">{p.khmer}</span> {p.text}</li>
                ))}
              </ol>
            </div>
            <p className="sy-note">
              A respectful, community-verifiable guide Sak Yant is sacred and its meanings vary by
              lineage. Confirm with a Khmer master.
            </p>
          </div>
        )}

        {mode === "shops" && (
          <div className="sy-shops">
            <div className="sy-card sy-cta">
              <div className="sy-info-head"><span className="khmer">សាក់យ័ន្តពិត</span> <b>Receive a real Sak Yant</b></div>
              <p className="sy-desc">{REFERRAL.note}</p>
              <a className="sy-cta-btn" href={REFERRAL.url} target="_blank" rel="noopener noreferrer">
                {REFERRAL.org} ↗
              </a>
            </div>
            {REFERRAL.studios.length > 0 ? (
              <ul className="sy-studios">
                {REFERRAL.studios.map((st) => (
                  <li key={st.name} className="sy-studio">
                    <b>{st.name}</b> <span className="sy-city">· {st.city}</span>
                    {st.url && <a href={st.url} target="_blank" rel="noopener noreferrer">↗</a>}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="sy-note">
                No verified practitioner directory is available yet. This external link does not imply a partnership with the Federation.
              </p>
            )}
            <p className="sy-note">
              CamboVerse does not sell tattoos or take a fee this is a bridge to Cambodia's living
              practitioners, so the tradition (and the artists) are supported at the source.
            </p>
          </div>
        )}
      </div>

    </div>
  );
}
