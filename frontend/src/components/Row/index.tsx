import React from "react";
import { cn } from "@/lib/utils";

interface RowProps {
    children: React.ReactNode;
    className?: string;
    gap?: number;
}

/**
 * Row component for horizontal flex layouts
 * Follows frontend standards - use instead of raw divs with flex classes
 */
const Row: React.FC<RowProps> = ({ children, className, gap = 4 }) => {
    return (
        <div className={cn("flex flex-wrap", `gap-${gap}`, className)}>
            {children}
        </div>
    );
};

export default Row;
