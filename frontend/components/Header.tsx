import Image from "next/image";
import Link from "next/link";
import { getServerUser } from "@/lib/auth";
import NavMenu from "@/components/NavMenu";
import logoStyles from "@/components/Logo.module.css";
import styles from "@/components/Navbar.module.css";

export default async function Header() {
  const user = await getServerUser();

  return (
    <header className={styles["header"]}>
      <div className={styles["header-inner"]}>
        <Link href="/" className={logoStyles["logo"]} style={{ textDecoration: "none" }}>
          <Image src="/logo.png" alt="Pixanzo logo" width={1663} height={383} className={logoStyles["logo-img"]} priority />
        </Link>

        <div className={styles["search-bar"]}>
          <svg className={styles["search-icon"]} width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.35-4.35" />
          </svg>
          <input type="text" placeholder="Search 150+ online tools..." disabled aria-label="Search tools (coming soon)" />
        </div>

        <NavMenu user={user} />
      </div>
    </header>
  );
}
