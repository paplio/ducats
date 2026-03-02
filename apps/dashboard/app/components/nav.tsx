import Link from "next/link";

const navItems = [
  { href: "/overview", label: "Overview" },
  { href: "/strategies", label: "Strategies" },
  { href: "/trades", label: "Trades" },
  { href: "/lab", label: "Lab" },
  { href: "/settings", label: "Settings" }
];

export function TopNav() {
  return (
    <header className="topbar">
      <div className="brand">Ducats Control</div>
      <nav>
        <ul className="navList">
          {navItems.map((item) => (
            <li key={item.href}>
              <Link href={item.href}>{item.label}</Link>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  );
}
