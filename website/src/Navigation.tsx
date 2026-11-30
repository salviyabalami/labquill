import { useEffect, useRef, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import {
  BookOpen,
  ClipboardCheck,
  Feather,
  FlaskConical,
  FolderGit2,
  Github,
  Home,
  Library,
  Menu,
  Route,
  Terminal,
  X,
} from "lucide-react";
import { repo } from "./shared";

const groups = [
  { name: "", links: [{ title: "Home", to: "/", icon: Home }] },
  {
    name: "Learn",
    links: [
      { title: "Workflow", to: "/workflow", icon: Route },
      { title: "Best Practices", to: "/best-practices", icon: BookOpen },
    ],
  },
  {
    name: "Build",
    links: [
      { title: "Prompt Library", to: "/prompts", icon: Terminal },
      { title: "Toolkit", to: "/toolkit", icon: FolderGit2 },
      { title: "Checklist", to: "/checklist", icon: ClipboardCheck },
    ],
  },
  {
    name: "Research",
    links: [
      { title: "Evaluation", to: "/evaluation", icon: FlaskConical },
      { title: "About & References", to: "/about", icon: Library },
    ],
  },
];
function Brand({ onClick }: { onClick?: () => void }) {
  return (
    <Link to="/" className="brand" aria-label="Labquill home" onClick={onClick}>
      <Feather />
      <span className="nav-label">
        labquill<b>.</b>
      </span>
    </Link>
  );
}
type Props = {
  dark: boolean;
  switchTheme: () => void;
  children: React.ReactNode;
};
export function Navigation({ dark, switchTheme, children }: Props) {
  const { pathname } = useLocation();
  const [mobile, setMobile] = useState(
    () => matchMedia("(max-width: 900px), (hover: none)").matches,
  );
  const [open, setOpen] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);

  const close = () => dialog.current?.close();
  useEffect(() => {
    const media = matchMedia("(max-width: 900px), (hover: none)");
    const resize = () => {
      if (!media.matches) dialog.current?.close();
      setMobile(media.matches);
    };
    media.addEventListener("change", resize);
    return () => media.removeEventListener("change", resize);
  }, []);
  useEffect(() => {
    dialog.current?.close();
  }, [pathname]);
  useEffect(() => {
    if (!open) return;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = previous;
    };
  }, [open]);
  const contents = (
    <>
      <div className="sidebar-brand">
        <Brand onClick={close} />
        {mobile && (
          <button
            className="iconbtn"
            aria-label="Close navigation"
            onClick={close}
          >
            <X />
          </button>
        )}
      </div>
      <nav aria-label="Main navigation">
        {groups.map((group) => (
          <div className="nav-group" key={group.name}>
            {group.name && (
              <h2>
                <span className="nav-label">{group.name}</span>
              </h2>
            )}
            {group.links.map(({ title, to, icon: Icon }) => (
              <NavLink
                end={to === "/"}
                key={to}
                to={to}
                onClick={close}
                aria-label={title}
              >
                <Icon />
                <span className="nav-label">{title}</span>
              </NavLink>
            ))}
          </div>
        ))}
      </nav>
      <div className="sidebar-utils">
        <a href={repo} aria-label="GitHub Repository">
          <Github />
          <span className="nav-label">GitHub Repository</span>
        </a>
        <button
          role="switch"
          aria-checked={dark}
          aria-label="Dark Mode"
          onClick={switchTheme}
        >
          <span className="switch-track" aria-hidden="true" />
          <span className="nav-label">Dark Mode</span>
        </button>
      </div>
    </>
  );
  return (
    <div
      className={
        mobile ? "shell mobile" : pathname === "/" ? "shell" : "shell compact"
      }
    >
      {mobile ? (
        <>
          <header className="mobile-bar">
            <Brand />
            <button
              className="iconbtn"
              aria-expanded={open}
              aria-controls="mobile-navigation"
              aria-label="Open navigation"
              onClick={() => {
                dialog.current?.showModal();
                setOpen(true);
              }}
            >
              <Menu />
            </button>
          </header>
          <dialog
            ref={dialog}
            id="mobile-navigation"
            aria-label="Site navigation"
            onClose={() => setOpen(false)}
            onClick={(e) => {
              if (
                e.target === e.currentTarget &&
                e.clientX >= e.currentTarget.getBoundingClientRect().right
              )
                close();
            }}
          >
            <div className="sidebar drawer">{contents}</div>
          </dialog>
        </>
      ) : (
        <aside className="sidebar desktop-sidebar">{contents}</aside>
      )}
      {children}
    </div>
  );
}
