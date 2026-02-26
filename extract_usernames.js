// Скрипт для извлечения @username всех CS2/CSGO групп с tgramsearch.com

const CHANNEL_IDS = [
    3781850820,  // Чат CS2 NEWS
    3949097925,  // CS2NEWS
    4917702189,  // ONLY CS2
    6551267253,  // Закулисье CS2
    3731205687,  // CSGORUN
    3494092887,  // Counter-Strike 2 | Скины
    3323051811,  // Новости КС 2
    3574379379,  // CS2 AFK
    5248805904,  // SKINBOX
    5573536584,  // НАШ КС
    3825327459,  // ZEUS CS:GO
    6572978838,  // Подвал CS
    4696199847,  // NAME CS2
    3681030942,  // Dota 2 | CS:GO
    4983524439,  // HUSH x CS2
];

async function extractUsername(channelId) {
    const url = `https://tgramsearch.com/join/${channelId}`;
    
    try {
        const response = await fetch(url);
        const html = await response.text();
        
        // Ищем tg://resolve?domain=
        const match = html.match(/tg:\/\/resolve\?domain=([a-zA-Z0-9_]+)/);
        
        if (match) {
            const username = '@' + match[1];
            
            // Ищем название
            const titleMatch = html.match(/<h1[^>]*>([^<]+)<\/h1>/);
            const title = titleMatch ? titleMatch[1].trim() : 'Unknown';
            
            // Проверяем тип
            const isChat = title.toLowerCase().includes('чат') || title.toLowerCase().includes('chat');
            
            return {
                username,
                title,
                isChat,
                id: channelId
            };
        }
        
        return null;
    } catch (e) {
        console.error(`Ошибка ${channelId}:`, e);
        return null;
    }
}

async function main() {
    console.log('Извлекаю @username...\n');
    
    const results = [];
    
    for (let i = 0; i < CHANNEL_IDS.length; i++) {
        const channelId = CHANNEL_IDS[i];
        console.log(`[${i+1}/${CHANNEL_IDS.length}] Обрабатываю ${channelId}...`);
        
        const result = await extractUsername(channelId);
        
        if (result) {
            results.push(result);
            const type = result.isChat ? 'ЧАТ' : 'Канал';
            console.log(`  ✅ ${type}: ${result.username} - ${result.title}`);
        }
        
        // Задержка
        await new Promise(resolve => setTimeout(resolve, 1000));
    }
    
    console.log('\n' + '='.repeat(60));
    console.log(`Найдено: ${results.length}`);
    console.log('='.repeat(60) + '\n');
    
    // Фильтруем только чаты
    const chats = results.filter(r => r.isChat);
    
    console.log('💬 ЧАТЫ:\n');
    console.log('TARGET_GROUPS = [');
    chats.forEach(chat => {
        console.log(`    '${chat.username}',  # ${chat.title}`);
    });
    console.log(']\n');
    
    console.log('\n📋 ВСЕ:\n');
    console.log('TARGET_GROUPS = [');
    results.forEach(r => {
        const type = r.isChat ? 'ЧАТ' : 'Канал';
        console.log(`    '${r.username}',  # ${type}: ${r.title}`);
    });
    console.log(']');
    
    return results;
}

// Запуск
main().then(results => {
    console.log('\n✅ Готово!');
});
