import { useState, useEffect } from 'react';
import { supabase } from '../database/supabase';
import useSessionStore from '../store/useSessionStore';

async function fetchUserHistory(uid) {
    const { data } = await supabase
        .from("Sessions")
        .select("sid, title")
        .eq("uid", uid);

    if (Array.isArray(data) && data.length) {
        return data;
    }
    console.log("User " + uid + " has no histories");
    return [];
}

function useFetchUserHistory(uid) {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(false);

    useEffect(() => {
        const fetchData = async (showLoading) => {
            setLoading(showLoading);
            setError(false);
            try {
                setHistory(await fetchUserHistory(uid) ?? []);
            } catch (err) {
                console.error(err.message);
                setError(true);
            } finally {
                setLoading(false);
            }
        };

        fetchData(true);

        const channel = supabase
            .channel("sessions")
            .on('postgres_changes', { event: '*', schema: 'public', table: 'Sessions', filter: `uid=eq.${uid}` },
                () => fetchData(false))
            .subscribe();

        return () => { supabase.removeChannel(channel); };
    }, [uid]);

    return [history, loading, error];
}

function RenameButtonComponent({ sid }) {
    const [isTooltipVisible, setIsTooltipVisible] = useState(false);
    const [newName, setNewName] = useState("");

    const onSubmit = (e) => {
        e.preventDefault();
        renameSession(sid, e.target.elements.newNameInput.value);
        setNewName("");
        setIsTooltipVisible(false);
    };

    return (
        <div onClick={() => setIsTooltipVisible(!isTooltipVisible)} className="session-mod-btn rename-tooltip-holder">✏️
            <div onClick={(e) => e.stopPropagation()} className={`rename-delete-tooltip ${isTooltipVisible ? 'visible' : 'hidden'}`}>
                <form onSubmit={onSubmit}>
                    <input type="text" id="newNameInput" value={newName} onChange={(e) => setNewName(e.target.value)} />
                </form>
            </div>
        </div>
    );
}

function DeleteButtonComponent({ sid }) {
    const [isTooltipVisible, setIsTooltipVisible] = useState(false);

    const onSubmit = (e) => {
        e.preventDefault();
        deleteSession(sid);
        setIsTooltipVisible(false);
    };

    return (
        <div onClick={() => setIsTooltipVisible(!isTooltipVisible)} className="session-mod-btn delete-tooltip-holder">❌
            <div onClick={(e) => e.stopPropagation()} className={`rename-delete-tooltip ${isTooltipVisible ? 'visible' : 'hidden'}`}>
                <p>Are you sure?</p>
                <form onSubmit={onSubmit}>
                    <button type="submit">Delete</button>
                </form>
            </div>
        </div>
    );
}

export function HistoryComponent({ onSelectSession }) {
    const { uid, sid } = useSessionStore();
    const [history, loading, error] = useFetchUserHistory(uid);

    if (loading) return <div>Loading...</div>;
    if (error) return <div>Couldn't load history :c</div>;

    return (
        <ul>
            {history.map(session => (
                <li key={session.sid}>
                    <div className="session-btn-container">
                        <button
                            onClick={() => onSelectSession(session.sid)}
                            className={session.sid === sid ? "session-btn active-session" : "session-btn"}
                        >
                            {session.title}
                        </button>
                        <RenameButtonComponent sid={session.sid} />
                        <DeleteButtonComponent sid={session.sid} />
                    </div>
                </li>
            ))}
        </ul>
    );
}

export async function insertSession(uid) {
    const { data, error } = await supabase
        .from("Sessions")
        .insert({ uid, title: "New Session" })
        .select();

    if (error) {
        console.error(error);
        return 0;
    }
    return data[0].sid;
}

export async function renameSession(sid, newName) {
    const { error } = await supabase
        .from("Sessions")
        .update({ title: newName })
        .eq("sid", sid);

    if (error) console.error("Renaming Error");
}

export async function deleteSession(sid) {
    const { error } = await supabase
        .from("Sessions")
        .delete()
        .eq("sid", sid);

    if (error) console.error("Deletion Error");
}
