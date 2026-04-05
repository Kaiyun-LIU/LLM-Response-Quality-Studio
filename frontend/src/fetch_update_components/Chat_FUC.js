import { useState, useEffect, useRef } from 'react';
import { supabase } from '../database/supabase';
import useSessionStore from '../store/useSessionStore';
import { insertSession } from './History_FUC';

async function fetchChat(sid) {
    const { data, error } = await supabase
        .from("Messages")
        .select("message, llm")
        .eq("sid", sid)
        .order("mid", { ascending: true });

    if (Array.isArray(data)) {
        useSessionStore.getState().setSessionMessages(data);
        return data;
    } else {
        console.error(error);
        return [];
    }
}

function useFetchChat() {
    const sid = useSessionStore((s) => s.sid);
    const [chat, setChat] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(false);

    useEffect(() => {
        const fetchData = async (showLoading) => {
            if (sid === 0) return;
            setLoading(showLoading);
            setError(false);
            try {
                const data = await fetchChat(sid);
                setChat(data);
            } catch (err) {
                console.error(err.message);
                setError(true);
            } finally {
                setLoading(false);
            }
        };

        fetchData(true);

        const channel = supabase
            .channel(`messages:${sid}`)
            .on('postgres_changes', { event: '*', schema: 'public' }, () => fetchData(false))
            .subscribe();

        return () => { supabase.removeChannel(channel); };
    }, [sid]);

    return [chat, loading, error];
}

export function ChatComponent() {
    const sid = useSessionStore((s) => s.sid);
    const [chat, loading, error] = useFetchChat();
    const endRef = useRef(null);

    useEffect(() => {
        if (endRef.current) {
            endRef.current.scrollIntoView({ behavior: "smooth", block: "end" });
        }
    }, [chat]);

    if (sid === 0) return <div>Select a session or send a message to create a new one!</div>;
    if (loading) return <div>Loading...</div>;
    if (error) return <div>Couldn't load chat :c</div>;

    let turn = 0;
    let printTurn = true;
    let currentTurnElements = [];
    const turnGroups = [];

    chat.forEach((msgData, i) => {
        if (printTurn) {
            turn += 1;
            currentTurnElements.push(
                <p className="turn-label" key={`turn-${turn}-${i}`}>turn {turn}</p>
            );
            printTurn = false;
        }
        currentTurnElements.push(
            <div className={msgData.llm ? "message llm" : "message user"} key={`msg-${turn}-${i}`}>
                <span className="role-label">{msgData.llm ? "assistant" : "user"}</span>
                <p>{msgData.message}</p>
            </div>
        );
        if (msgData.llm) {
            turnGroups.push(currentTurnElements);
            currentTurnElements = [];
            printTurn = true;
        }
    });

    if (currentTurnElements.length) {
        turnGroups.push(currentTurnElements);
    }

    return (
        <>
            {turnGroups.flat()}
            <div ref={endRef} />
        </>
    );
}

export async function insertChat(message, isLlm) {
    const { uid, sid, setSid } = useSessionStore.getState();
    let currentSid = sid;

    if (currentSid === 0) {
        const nsid = await insertSession(uid);
        if (!nsid) {
            console.error("Couldn't create new session");
            return;
        }
        setSid(nsid);
        currentSid = nsid;
    }

    const { error } = await supabase
        .from("Messages")
        .insert({ sid: currentSid, message, llm: isLlm });

    if (error) {
        console.error("Couldn't push message:", message);
    }
}
