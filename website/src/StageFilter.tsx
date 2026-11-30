import { useEffect, useId, useRef, useState } from "react";
import { Check, ChevronDown } from "lucide-react";
import { stageName } from "./Guide";

export function StageFilter({
  stages,
  value,
  onChange,
}: {
  stages: string[];
  value: string;
  onChange: (stage: string) => void;
}) {
  const options = ["", ...stages];
  const selected = options.indexOf(value);
  const [open, setOpen] = useState(false);
  const [cursor, setCursor] = useState(selected);
  const root = useRef<HTMLDivElement>(null);
  const id = useId();
  function show() {
    setCursor(selected);
    setOpen(true);
  }
  function choose(index: number) {
    onChange(options[index]);
    setOpen(false);
  }
  useEffect(() => {
    if (!open) return;
    const outside = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, [open]);
  return (
    <div className="stage-filter field" ref={root}>
      <label htmlFor={id}>Development stage</label>
      <button
        type="button"
        id={id}
        role="combobox"
        aria-expanded={open}
        aria-controls={id + "-list"}
        aria-activedescendant={open ? id + "-" + cursor : undefined}
        onBlur={() => setOpen(false)}
        onClick={() => (open ? setOpen(false) : show())}
        onKeyDown={(e) => {
          if (e.key === "Tab") {
            setOpen(false);
            return;
          }
          if (e.key === "Escape") {
            if (open) {
              e.preventDefault();
              setOpen(false);
            }
            return;
          }
          if (
            !["ArrowDown", "ArrowUp", "Home", "End", "Enter", " "].includes(
              e.key,
            )
          )
            return;
          e.preventDefault();
          if (e.key === "Home" || e.key === "End") {
            setOpen(true);
            setCursor(e.key === "Home" ? 0 : options.length - 1);
          } else if (!open) show();
          else if (e.key === "Enter" || e.key === " ") choose(cursor);
          else
            setCursor((i) =>
              Math.max(
                0,
                Math.min(
                  options.length - 1,
                  i + (e.key === "ArrowDown" ? 1 : -1),
                ),
              ),
            );
        }}
      >
        {value ? stageName(value) : "All stages"}
        <ChevronDown aria-hidden="true" />
      </button>
      <div
        id={id + "-list"}
        role="listbox"
        aria-label="Development stages"
        aria-hidden={!open}
        className="stage-options"
        data-open={open}
      >
        {options.map((stage, i) => (
          <div
            key={stage}
            role="option"
            id={id + "-" + i}
            aria-selected={stage === value}
            data-current={cursor === i}
            onPointerMove={() => setCursor(i)}
            onMouseDown={(e) => e.preventDefault()}
            onClick={() => choose(i)}
          >
            {stage ? stageName(stage) : "All stages"}
            {stage === value && <Check aria-hidden="true" />}
          </div>
        ))}
      </div>
    </div>
  );
}
