import { useState, useEffect, useRef } from 'react';
import { supabase } from '../database/supabase';
import useSessionStore from '../store/useSessionStore';

async function fetchErrors(sid) {
    const { data } = await supabase
        .from("Errors")
        .select("message, turn")
        .eq("sid", sid)
        .order("turn", { ascending: true });

    return Array.isArray(data)
        ? data.map((err, idx) => {
            const turnNum = Number(err.turn);
            return { ...err, turn: Number.isFinite(turnNum) && turnNum > 0 ? turnNum : idx + 1 };
        })
        : [];
}

function useFetchErrors() {
    const sid = useSessionStore((s) => s.sid);
    const [errors, setErrors] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(false);

    useEffect(() => {
        const fetchData = async (showLoading) => {
            if (sid === 0) return;
            setLoading(showLoading);
            setError(false);
            try {
                setErrors(await fetchErrors(sid));
            } catch (err) {
                console.error(err.message);
                setError(true);
            } finally {
                setLoading(false);
            }
        };

        fetchData(true);

        const channel = supabase
            .channel(`errors:${sid}`)
            .on('postgres_changes', { event: '*', schema: 'public' }, () => fetchData(false))
            .subscribe();

        return () => { supabase.removeChannel(channel); };
    }, [sid]);

    return [errors, loading, error];
}

function parseRuleMessage(message) {
    const match = message.match(/^([✓✗])\s+\[([A-Z_a-z]+)\]\s+(.+)$/);
    if (!match) return { passed: null, ruleName: null, detail: message };
    return { passed: match[1] === "✓", ruleName: match[2].toUpperCase(), detail: match[3] };
}

export function renderErrors(errors) {
    if (!errors.length) return [];

    const byTurn = new Map();
    errors.forEach((err) => {
        if (!byTurn.has(err.turn)) byTurn.set(err.turn, []);
        byTurn.get(err.turn).push(err.message);
    });

    return Array.from(byTurn.entries()).map(([turn, messages]) => {
        const parsed = messages.map(parseRuleMessage);
        const knownRules = parsed.filter((p) => p.ruleName !== null);
        const passed = knownRules.filter((p) => p.passed).length;
        const total = knownRules.length;
        const allPassed = total > 0 && passed === total;

        const headerStyle = {
            display: "flex", justifyContent: "space-between", alignItems: "center",
            padding: "6px 10px",
            background: allPassed ? "#f0fdf4" : "#fef2f2",
            borderBottom: "1px solid #e5e7eb",
            borderRadius: "10px 10px 0 0",
        };
        const rowStyle = (p) => ({
            display: "flex", alignItems: "flex-start", gap: "8px",
            padding: "5px 10px",
            background: p === true ? "#f0fdf4" : p === false ? "#fef2f2" : "#fafafa",
            borderBottom: "1px solid #f3f4f6",
        });
        const dotStyle = (p) => ({
            marginTop: "2px", flexShrink: 0,
            width: "10px", height: "10px", borderRadius: "50%",
            background: p === true ? "#22c55e" : p === false ? "#ef4444" : "#9ca3af",
        });

        return (
            <div key={turn} style={{ border: "1px solid #e5e7eb", borderRadius: "10px", marginBottom: "10px", overflow: "hidden" }}>
                <div style={headerStyle}>
                    <span style={{ fontSize: "0.75rem", fontWeight: "700", color: "#6b7280" }}>TURN {turn}</span>
                    {total > 0 && (
                        <span style={{ fontSize: "0.75rem", fontWeight: "700", color: allPassed ? "#16a34a" : "#dc2626" }}>
                            {passed}/{total} passed
                        </span>
                    )}
                </div>
                {parsed.map((p, i) => (
                    <div key={i} style={rowStyle(p.passed)}>
                        <div style={dotStyle(p.passed)} />
                        {p.ruleName && (
                            <span style={{ fontSize: "0.72rem", fontWeight: "700", color: "#6b7280", minWidth: "80px", textTransform: "uppercase", flexShrink: 0 }}>
                                {p.ruleName}
                            </span>
                        )}
                        <span style={{ fontSize: "0.78rem", color: "#374151", lineHeight: 1.4 }}>{p.detail}</span>
                    </div>
                ))}
            </div>
        );
    });
}

export function ErrorsComponent() {
    const sid = useSessionStore((s) => s.sid);
    const [errors, loading, error] = useFetchErrors();
    const endRef = useRef(null);

    useEffect(() => {
        if (endRef.current) {
            endRef.current.scrollIntoView({ behavior: "smooth", block: "end" });
        }
    }, [errors]);

    if (sid === 0) return <div></div>;
    if (loading) return <div>Loading...</div>;
    if (error) return <div>Couldn't load errors :c</div>;

    return (
        <>
            {renderErrors(errors)}
            <div ref={endRef} />
        </>
    );
}

export async function insertError(message, turn) {
    const { sid } = useSessionStore.getState();
    const { error } = await supabase
        .from("Errors")
        .insert({ sid, message, turn });

    if (error) {
        console.error("Couldn't push error:", message);
    }
}
