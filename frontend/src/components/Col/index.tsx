import React from "react";
import { cn } from "@/lib/utils";

interface ColProps {
    children: React.ReactNode;
    className?: string;
    span?: number; // 1-12 for grid columns
}

/**
 * Col component for grid column layouts
 * Follows frontend standards - use with Row component
 */
const Col: React.FC<ColProps> = ({ children, className, span }) => {
    const spanClass = span ? `col-span-${span}` : "";

    return (
        <div className={cn("flex-1 min-w-0", spanClass, className)}>
            {children}
        </div>
    );
};

export default Col;
