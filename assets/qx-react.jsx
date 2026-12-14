import React from "react";
import { motion } from "framer-motion";
import { Virtuoso } from "react-virtuoso";
import { DndContext, PointerSensor, KeyboardSensor, closestCenter, useSensor, useSensors } from "@dnd-kit/core";
import { SortableContext, arrayMove, horizontalListSortingStrategy, sortableKeyboardCoordinates, useSortable } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import Zoom from "react-medium-image-zoom";
import "react-medium-image-zoom/dist/styles.css";

const SPRING = { type: "spring", stiffness: 260, damping: 28, mass: 0.9 };

export function Motion({ children, delay = 0, y = 14, scale = 0.985, className = "", ...rest }) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y, scale }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ ...SPRING, delay }}
      {...rest}
    >
      {children}
    </motion.div>
  );
}

function renderer(type) {
  const fn = typeof type === "function" ? type : type && typeof type.type === "function" ? type.type : null;
  return fn && !fn.prototype?.isReactComponent ? fn : null;
}

function unwrap(node, out = []) {
  React.Children.forEach(node, (child) => {
    const fn = React.isValidElement(child) ? renderer(child.type) : null;
    if (fn) {
      unwrap(fn(child.props), out);
    } else if (React.isValidElement(child) && child.type === React.Fragment) {
      unwrap(child.props.children, out);
    } else if (child !== null && child !== undefined && child !== false) {
      out.push(child);
    }
  });
  return out;
}

export function VirtualList({ children, className = "", rowGap = 12, ...rest }) {
  const rows = unwrap(children);
  return (
    <Virtuoso
      useWindowScroll
      totalCount={rows.length}
      increaseViewportBy={400}
      className={className}
      itemContent={(i) => <div style={{ paddingBottom: rowGap }}>{rows[i]}</div>}
      {...rest}
    />
  );
}

function Sortable({ id, children }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id });
  return (
    <div
      ref={setNodeRef}
      style={{ transform: CSS.Transform.toString(transform), transition, zIndex: isDragging ? 5 : "auto", opacity: isDragging ? 0.85 : 1, touchAction: "none", cursor: "grab" }}
      {...attributes}
      {...listeners}
    >
      {children}
    </div>
  );
}

export function SortableStrip({ children, items = [], onReorder, className = "" }) {
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates })
  );
  const rows = React.Children.toArray(children);
  const ids = items.map(String);
  const end = ({ active, over }) => {
    if (!over || active.id === over.id) return;
    const next = arrayMove(ids, ids.indexOf(String(active.id)), ids.indexOf(String(over.id)));
    if (onReorder) onReorder(next);
  };
  return (
    <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={end}>
      <SortableContext items={ids} strategy={horizontalListSortingStrategy}>
        <div className={className}>
          {ids.map((id, i) => (
            <Sortable key={id} id={id}>{rows[i]}</Sortable>
          ))}
        </div>
      </SortableContext>
    </DndContext>
  );
}

export function ZoomBox({ children, className = "" }) {
  return (
    <Zoom zoomMargin={24}>
      <div className={className}>{children}</div>
    </Zoom>
  );
}
