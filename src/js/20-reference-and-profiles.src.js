/* Mandatory known-answer startup gate. Public vector keys are never wallets.
 * One lifecycle, no randomness/network/DOM, no alternate signature implementation.
 * Matching these answers detects exercised faults, not a malicious publisher/browser.
 */
const TBW_REFERENCE_VECTORS = Object.freeze([{"sk":"52fcbf0f427ac1cd53b80dddf97909a50ee834fe73e7c6a9e15114612e9a47fe","msghash":"575af836ee6f5c6137f96227ea6446ba3df8ea1190dfc8421629275c01d11dce","plain_der":"304402201f2fcbfd064041040198b0ba220eff6981eeb7a17879ae7891f3b23c2cefce5602201ecd2a019deb5305f0b743e428b21f9487745fc58375337cdf95a0285271b46a","grind_core_der":"304402201f2fcbfd064041040198b0ba220eff6981eeb7a17879ae7891f3b23c2cefce5602201ecd2a019deb5305f0b743e428b21f9487745fc58375337cdf95a0285271b46a","grind_embit_der":"304402201f2fcbfd064041040198b0ba220eff6981eeb7a17879ae7891f3b23c2cefce5602201ecd2a019deb5305f0b743e428b21f9487745fc58375337cdf95a0285271b46a"},{"sk":"cc690b1907b41128e7ce25c02e0f005cbd0657bd004299cc1122826c4ad6567d","msghash":"1a2d3a4fa40190bea3ed4ea22c1cdef67b13f9dec9a1d246768186dfdae50758","plain_der":"30440220111920b33b35c5e47c5f76af827ca0fc387d339dab5ccdcf20e3ac395c49e6d2022029acb1d1a55f739446fbd068e014b26dd9f3e524bf17fd43ecb701962147da0a","grind_core_der":"30440220111920b33b35c5e47c5f76af827ca0fc387d339dab5ccdcf20e3ac395c49e6d2022029acb1d1a55f739446fbd068e014b26dd9f3e524bf17fd43ecb701962147da0a","grind_embit_der":"30440220111920b33b35c5e47c5f76af827ca0fc387d339dab5ccdcf20e3ac395c49e6d2022029acb1d1a55f739446fbd068e014b26dd9f3e524bf17fd43ecb701962147da0a"},{"sk":"4142d15b81c9342ff988ae8158e4fe8351244a23f31b2ec096af77686fd3840d","msghash":"4ea156d61bf28ef130129b08a18e6aef78aa33be07285196d42d3306a1f3f5a4","plain_der":"304402201cfc98e90cee55a46b11e4efeb386a9f90cfbe43adf45ea2c4ed4e018da3f23c022025c51fa845f6a60cddce2a8da80467ccf3d480505d4a27dcaa4bfdca25f7b47e","grind_core_der":"304402201cfc98e90cee55a46b11e4efeb386a9f90cfbe43adf45ea2c4ed4e018da3f23c022025c51fa845f6a60cddce2a8da80467ccf3d480505d4a27dcaa4bfdca25f7b47e","grind_embit_der":"304402201cfc98e90cee55a46b11e4efeb386a9f90cfbe43adf45ea2c4ed4e018da3f23c022025c51fa845f6a60cddce2a8da80467ccf3d480505d4a27dcaa4bfdca25f7b47e"},{"sk":"702639898c6d71da057493c8c45dcbd70e92f84b6414b4da31b3cb5411306be2","msghash":"4b46953b82b37483f2ca447361eae3040dec8ad6a2ec05762af8337097f2a4d7","plain_der":"304402202dbdf0d2cf20948242624b8ffe212457b5ca769b38db8b7da42ebf38a5aa196502206334b1fbe4a6314aca3ccc5c602e106525798f0c04f4f47e031d3fd5a6bc69ec","grind_core_der":"304402202dbdf0d2cf20948242624b8ffe212457b5ca769b38db8b7da42ebf38a5aa196502206334b1fbe4a6314aca3ccc5c602e106525798f0c04f4f47e031d3fd5a6bc69ec","grind_embit_der":"304402202dbdf0d2cf20948242624b8ffe212457b5ca769b38db8b7da42ebf38a5aa196502206334b1fbe4a6314aca3ccc5c602e106525798f0c04f4f47e031d3fd5a6bc69ec"},{"sk":"8a10720d84a5f19b108d514ef2ee63901eb1b281aa6cb83e88501048dbe899bf","msghash":"912f2147d73cf502dc4f87c582b44b6a4a7b6a04f073a229338c55ab76cb4954","plain_der":"304402203abcef62880361e2be8265fa410da260ff268eb9a51bbd857111ba41c0a38d7c0220446da09cef5deb342ea1dbec048d99bc5e7b88a445d7e209957bf9b743eaf250","grind_core_der":"304402203abcef62880361e2be8265fa410da260ff268eb9a51bbd857111ba41c0a38d7c0220446da09cef5deb342ea1dbec048d99bc5e7b88a445d7e209957bf9b743eaf250","grind_embit_der":"304402203abcef62880361e2be8265fa410da260ff268eb9a51bbd857111ba41c0a38d7c0220446da09cef5deb342ea1dbec048d99bc5e7b88a445d7e209957bf9b743eaf250"},{"sk":"5350aad5cb0d75f1d301d89ce862dd266604dd5c97869798de01b7b25ece1438","msghash":"f178fd7051426a26bce74b174fdeb11441834f8d2c375feb543a8777714ccc45","plain_der":"3044022079b69c3db8818bef6340f8c27be71f7c0557600e8f06bd2e882fb3c7f22c3edb02204b4325df869bd3eca73c2f7fe7c1a64292b23652de4c65a668f54b9a3eed1005","grind_core_der":"3044022079b69c3db8818bef6340f8c27be71f7c0557600e8f06bd2e882fb3c7f22c3edb02204b4325df869bd3eca73c2f7fe7c1a64292b23652de4c65a668f54b9a3eed1005","grind_embit_der":"3044022079b69c3db8818bef6340f8c27be71f7c0557600e8f06bd2e882fb3c7f22c3edb02204b4325df869bd3eca73c2f7fe7c1a64292b23652de4c65a668f54b9a3eed1005"},{"sk":"ccfc43a401e7a9dff6a96e115905262ad061a2d4dc1b0593f42524c2f27386a0","msghash":"69ddb68232b53d673f9b34f91d923ef877eb44833ca9490db8feb2ec76fb2547","plain_der":"304402205232b4d3b49e2086b2a5da792c7616034aeb82297745b069ac628b2420fd9d5f022063ee741ca95fb4e9d3be88851207b49d4ee58f743abff4ac78669342fbf90991","grind_core_der":"304402205232b4d3b49e2086b2a5da792c7616034aeb82297745b069ac628b2420fd9d5f022063ee741ca95fb4e9d3be88851207b49d4ee58f743abff4ac78669342fbf90991","grind_embit_der":"304402205232b4d3b49e2086b2a5da792c7616034aeb82297745b069ac628b2420fd9d5f022063ee741ca95fb4e9d3be88851207b49d4ee58f743abff4ac78669342fbf90991"},{"sk":"942d9bdfb2574ae3190f93fd6fa865b48ed85b6958341f84b407b3a3f68be2d3","msghash":"dd4723fbe8cb3e077dff9f28d2c093f9637e61d719345d16683dffa4e834de97","plain_der":"304402204326ee7ad65254ad99fccbb73da3183bd1ae4b462e68e41de71074173ef3cf6802206c18063622c682d1ca5320935f0cf2f78b060e7552a34b63e2428099690e1be4","grind_core_der":"304402204326ee7ad65254ad99fccbb73da3183bd1ae4b462e68e41de71074173ef3cf6802206c18063622c682d1ca5320935f0cf2f78b060e7552a34b63e2428099690e1be4","grind_embit_der":"304402204326ee7ad65254ad99fccbb73da3183bd1ae4b462e68e41de71074173ef3cf6802206c18063622c682d1ca5320935f0cf2f78b060e7552a34b63e2428099690e1be4"},{"sk":"729c70b2d8bc4faf3d429d6576c0ceee1bff92e11f0d711c5a6acc67038665d7","msghash":"944809815cfeb8ffcb9aa7c77c59cac25e35683f4a75fc2456ff94a88233545c","plain_der":"3045022100ac1e0229715a15e61007c539337898e3da2d14ad4e1b1b3401ae72c52a00ec5d02202d20e802fa1997e7b1b4102e86c6797941b697f117ce896f3e593627bb1f9e4b","grind_core_der":"304402205c0ffcd4ecd035f4caf101e94bb2355db34c3d79867c572074eae6ae17590aba022050d3a4092c729be8d07cc28ae6bfa44021e373ec786508ea81f1e7626a43b3d6","grind_embit_der":"304402205c0ffcd4ecd035f4caf101e94bb2355db34c3d79867c572074eae6ae17590aba022050d3a4092c729be8d07cc28ae6bfa44021e373ec786508ea81f1e7626a43b3d6"},{"sk":"9434a48ee539c19884c0088f6433f4ca0498b11845fb64b99c9c7ac5266f9387","msghash":"1d881a0036eb38cc1961ad264eb084248101ec87cbd485789a57c2e2e1ec8411","plain_der":"3045022100f399b5a1a54d852c608280f8b5b56a5160406feada27dbf66a9be6cebbc12177022077f8dbb15d81728c856f4eb858d0ff5a79c81468cc05fc4012f8477d5c138cb6","grind_core_der":"30440220156731f0918c094c1a52412a6795800168ffc9601f0e1beb02c9b57c564edf6502206e086a794c551f1f58ff05d84d05d80aa99ef45412e2661e54601776f0761f44","grind_embit_der":"30440220156731f0918c094c1a52412a6795800168ffc9601f0e1beb02c9b57c564edf6502206e086a794c551f1f58ff05d84d05d80aa99ef45412e2661e54601776f0761f44"},{"sk":"d1c6924f6e8ba269ef8e55918724243f1138992f8399d9132b23163c4219176a","msghash":"68ebc23ad56062a19d07481d774d126b6c346077c3e064f1db4f63b65ac31d36","plain_der":"3045022100ab65754638ad1c2b65a6308a384974987bdff80eb1e5d2e989e2a1fea6838af502206782a72de67ac4234b294359bbadc0a723be07c68ffb67d7b2e12707b36e1a97","grind_core_der":"304402205b8680e2aa7ab8ef2e454cf42188ac369f358876621d277ab3874f89fa96840c0220135603a1d18ab5e28dcb2427577f34b61587c5e1bd0ad5817b73c2a458cf0b11","grind_embit_der":"304402205b8680e2aa7ab8ef2e454cf42188ac369f358876621d277ab3874f89fa96840c0220135603a1d18ab5e28dcb2427577f34b61587c5e1bd0ad5817b73c2a458cf0b11"},{"sk":"385f4fffaeb06e9465aee36e960a547b84e2d592a9bceec4ad8bdb68592e1db7","msghash":"79f9d7f8ff7089aa0a9d4ad08e56371bebd0f8121c4266d6555eb10d798524de","plain_der":"3045022100abc54b64c3a578e3ef25e1389556c9e17b29edfdfe738c923032886f8b915d90022056aea335364acd0a462f3638b2480f4be693204b08621c9691c1bab0bd4d93cb","grind_core_der":"304402201e9d82610d215ddba4a6d365c836a9f830b2d0ffad93a19329334f5eb89849bb022029e4dd2ef34871edcb35953fba7aa20b0b8db61a299c8c5cd0ed675ac1b6af95","grind_embit_der":"304402201e9d82610d215ddba4a6d365c836a9f830b2d0ffad93a19329334f5eb89849bb022029e4dd2ef34871edcb35953fba7aa20b0b8db61a299c8c5cd0ed675ac1b6af95"},{"sk":"3b889e7b71bc19570234b080e42df732e93b0af627972cd8ae943f97ec27c34e","msghash":"4ace9c5053cceb2b7835fe98ec47d94580ef4fdb001251203faa97b87691af0e","plain_der":"304402210092c03d7ba313b217a5ec123815d178981f05a4329e39ea524de2f28da9a0ccfb021f35b47b9c19097e30909ca76c164c5471ed20af6a639579b22a4b940133f714","grind_core_der":"304402204b2b220004d9b07cb76fc8d9d7f4742b9dddef98ed32ac9f63969742cb87044402205b8095d5ed6a1cedce12f3a278fe52934072a7e4328feead4ffe966b930c19a5","grind_embit_der":"304402210092c03d7ba313b217a5ec123815d178981f05a4329e39ea524de2f28da9a0ccfb021f35b47b9c19097e30909ca76c164c5471ed20af6a639579b22a4b940133f714"},{"sk":"d697a0b295bc183ae7b16a1bb638229536744deee5cd45d933e29b27fe52b7c2","msghash":"33a777442bbeec0e5e3e05b246d223c727de23e310aa9f42a945b2fe1cd60063","plain_der":"3044022100b66329c521b09a3f86eafc8b4a11ebb2370655d527143c6c29d278a4919da299021f06e6b5e70586989630402b7eb4f6d17ff73eadb62988ada7f92423213b1c9e","grind_core_der":"3044022069ce39b216a3135d315d44d422f43d9f3e01a0c0a1e1f9bf630e7c1a72b34e9e0220684c95ee3857d1f22a5fd8a980b220912ce44d277191921223a698b2c35d3402","grind_embit_der":"3044022100b66329c521b09a3f86eafc8b4a11ebb2370655d527143c6c29d278a4919da299021f06e6b5e70586989630402b7eb4f6d17ff73eadb62988ada7f92423213b1c9e"},{"sk":"451efb6ca36b6dbe6f91c9a80e7c9e42c08c00134da99c47ba986950f3604b9c","msghash":"d2ca8f8bf016a4e05d1946468b82417a77fd667ddb86cf60ad74a26bb46e515f","plain_der":"3044022100aade3e8c891de47d001be30b01dd24fe15acd5529eaf5da686e17247bf678abe021f0653ff47e79b245c742561d83a817836fa7bbe9782f319eefba385f00405be","grind_core_der":"30440220635c9ed2330aa3a1f8b011ce89ff8bd7980b4b13afab64f130170f27d098450202201014dce0e7d22fdc13fa2af2752b0afd6ea193d200988f6387e6432d3f824857","grind_embit_der":"3044022100aade3e8c891de47d001be30b01dd24fe15acd5529eaf5da686e17247bf678abe021f0653ff47e79b245c742561d83a817836fa7bbe9782f319eefba385f00405be"},{"sk":"f4da0edbd9c831abbab89b03de35d5331e4f5f425b551cdff8c3d38c08ce799e","msghash":"b108a03bbbc8f5f2c6673f075b43faa6d85354a1f88298b79a9f61de2a3fb0dd","plain_der":"3043022100aaf3398f284d828cbe4cdc8e7eb8ec2521f29c309ce6f2ca66fa22a484a0ffca021e45f44b1521e2a1b1110abb9adb2054ccf7c7893c11d5ce452ae6193cde06","grind_core_der":"3044022033dabf3370d2f6578535bac8e38c29c7fcec1d331ed8a681003a1eae2857296d022068f21a91b307fb2753962650e6261626ca706c7910e403411d7e3a7fff2bb0d7","grind_embit_der":"3043022100aaf3398f284d828cbe4cdc8e7eb8ec2521f29c309ce6f2ca66fa22a484a0ffca021e45f44b1521e2a1b1110abb9adb2054ccf7c7893c11d5ce452ae6193cde06"}].map(row => Object.freeze(row)));
const tbwReferenceSelfTest = (() => {
    const schema = 'reference-known-answer-v1';
    const modes = Object.freeze([['plain','plain_der'],['grind-core','grind_core_der'],['grind-embit','grind_embit_der']].map(Object.freeze));
    const budgetMs = 10000;
    let state = Object.freeze({schema, phase:'unchecked', vectors:16, expectedSignatures:48, checked:0, code:null});
    const fail = (code, checked) => {
        if (state.phase !== 'failed') state = Object.freeze({schema, phase:'failed', vectors:16, expectedSignatures:48, checked, code});
        throw new TBWFailure('REFERENCE_SELF_CHECK', 'The built-in reference self-check failed. Do not use this copy. Verify a fresh release before trying again.');
    };
    const status = () => state;
    const plan = () => Object.freeze({schema, vectors:16, signatures:48, validAndWrongMessageChecks:true,
        cooperativeBudgetMs:budgetMs, usesWallet:false, usesRandomness:false, retry:'new verified page lifetime only'});
    const verify = () => {
        if (state.phase !== 'passed') throw new TBWFailure('REFERENCE_SELF_CHECK', 'The reference self-check has not passed. No test wallet may be created.');
        return state;
    };
    const apply = () => {
        if (state.phase === 'passed') return state;
        if (state.phase === 'failed') return fail(state.code, state.checked);
        if (state.phase !== 'unchecked') return fail('SELF_CHECK_REENTRANT', state.checked);
        state = Object.freeze({schema, phase:'checking', vectors:16, expectedSignatures:48, checked:0, code:null});
        let checked = 0;
        try {
            const start = performance.now();
            if (!Number.isFinite(start) || TBW_REFERENCE_VECTORS.length !== 16) return fail('SELF_CHECK_INPUT', checked);
            for (const row of TBW_REFERENCE_VECTORS) {
                const key = K.decode(row.sk), digest = K.decode(row.msghash);
                if (key.length !== 32 || digest.length !== 32) return fail('SELF_CHECK_INPUT', checked);
                const publicKey = qc.getPublicKey(key, true), wrong = Uint8Array.from(digest); wrong[0] ^= 1;
                for (const [method, field] of modes) {
                    const expected = K.decode(row[field]), actual = Op(digest, key, method);
                    if (K.encode(actual) !== row[field]) return fail('SELF_CHECK_ANSWER', checked);
                    if (!qc.verify(expected, digest, publicKey, {prehash:false,lowS:true,format:'der'})) return fail('SELF_CHECK_VALIDITY', checked);
                    if (qc.verify(expected, wrong, publicKey, {prehash:false,lowS:true,format:'der'})) return fail('SELF_CHECK_NEGATIVE', checked);
                    checked++;
                    const elapsed = performance.now() - start;
                    if (!Number.isFinite(elapsed) || elapsed < 0 || elapsed > budgetMs) return fail('SELF_CHECK_TIME', checked);
                    if (state.phase !== 'checking') return fail('SELF_CHECK_STATE', checked);
                }
            }
            if (checked !== 48) return fail('SELF_CHECK_COUNT', checked);
            state = Object.freeze({schema, phase:'passed', vectors:16, expectedSignatures:48, checked, code:null});
            return state;
        } catch (error) { return fail(state.phase === 'failed' ? state.code : 'SELF_CHECK_EXCEPTION', checked); }
    };
    // Rollback cannot certify/reset a failed runtime. Reload verified release bytes explicitly.
    const rollback = () => Object.freeze({state, reset:false, instruction:'Close this page and open a verified release; use a fresh disposable wallet.'});
    return Object.freeze({inspect:status, plan, apply, verify, status, rollback});
})();


/* Local rules for ordinary BIP84 requests only. This module has no key, signer,
 * network, policy selection, or journal access. See FIRMWARE.md for provenance. */
const TBW_PROFILES = tbwFreeze([
    {device:'SeedSigner',version:'0.8.8',kind:'seed',note:'Check change, fee, full spend and address index warnings.'},
    {device:'Krux',version:'26.11.0',kind:'krux',note:'Check input verification, address distance and fee warnings.'},
    {device:'COLDCARD Q',version:'1.5.3Q',kind:'coldcard',note:'Check payment details, fee, change and any locktime. Use only a temporary seed.'},
    {device:'COLDCARD Mk4',version:'5.6.3',kind:'coldcard',note:'Check payment details, fee, change and any locktime. Use only a temporary seed.'},
    {device:'COLDCARD Mk5',version:'5.6.3',kind:'coldcard',note:'Check payment details, fee, change and any locktime. Use only a temporary seed.'},
    {device:'Specter DIY',version:'1.10.5',kind:'specter',note:'Compare wallet ownership and every change destination with your known wallet policy.'},
    {device:'Passport Core',version:'2.4.0',kind:'passport',note:'Review every page, including any locktime or fee notice, before deciding whether to sign.'},
    {device:'Jade',version:'1.0.42',kind:'jade',note:'Check the input amounts, fee and any unverified input prompts. Stop if anything is unclear.'}
]);
const TBW_SCREEN_OUTCOMES=tbwFreeze({confirmed:'Screen matched the checklist',different:'Screen differed',refused:'Device refused',
    unknown:'Could not confirm',unsupported:'Unsupported on device',transfer:'Transfer failed',skipped:'Screen check skipped',
    unchecked:'Screen not checked'});
const TBW_SCREEN_WARNINGS=tbwFreeze({seed:{high_fee:'High Fee!',no_change:'Full Spend!',change_address_index_beyond_window:'Distant Address'},
    krux:{unverified_inputs:'Unverified input amounts!',distant_address:'Distant address!',high_fee:'High fees!'}});
function tbwDeviceProfile(device, firmware) {
    const version=String(firmware).trim().replace(/^v(?=\d)/i,'');
    return TBW_PROFILES.find(p=>p.device===device && p.version===version) || null;
}
function tbwReviewPlan(spec,summary,profile) {
    const expected=[], own=spec.outputs.filter(x=>x.dest.kind==='change');
    const change=own.filter(x=>x.dest.change===1).reduce((n,x)=>n+x.amountSats,0n);
    const spend=summary.outputSats-change, fee=summary.feeSats;
    const minIndex=Math.min(...spec.inputs.map(x=>x.addressIndex));
    const standard=spec.inputs.every(x=>x.account===0) && own.every(x=>x.dest.account===0);
    const kind=standard ? profile?.kind : null;
    const distant=window=>own.some(x=>x.dest.addressIndex>minIndex+window);
    let note=!standard ? 'Custom account path. No version-specific warning prediction. Check the account and all destinations.' :
        profile?.note || 'No device-specific warning predictions for this selection.';
    if(kind==='seed'){
        // 0.8.8 excludes internal change, includes self-transfers. Full Spend
        // depends on all own outputs. Keep Bitcoin amounts as integer sats.
        if(spend>0n && fee*4n>spend)expected.push('high_fee');
        if(!own.length)expected.push('no_change');
        if(distant(10000))expected.push('change_address_index_beyond_window');
    } else if(kind==='krux'){
        // Every input generated here is a P2WPKH witness UTXO.
        if(spec.inputs.length>1)expected.push('unverified_inputs');
        if(distant(1000))expected.push('distant_address');
        const base=spend || change;
        if(!base || (fee*10000n/base+9n)/10n>=100n)expected.push('high_fee');
    } else if(kind==='coldcard' || kind==='passport'){
        if(spec.lockTime)note+=' nLockTime '+spec.lockTime+(spec.inputs.every(i=>i.sequence===4294967295)?' (inactive with final sequences).':'.');
        if(kind==='coldcard' && spec.psbtVersion===2)note+=' This v2 request uses no per-input locktime requirements.';
    } else if(kind==='specter'){
        note+=' '+summary.changeOutputs+' change, '+summary.selfTransferOutputs+' self-transfer. Mixed-wallet inputs are outside this test.';
    } else if(kind==='jade'){
        note+=' This request supplies witness amounts only. Descriptor warnings are outside this test.';
    }
    const predictive=kind==='seed'||kind==='krux';
    const labels=expected.map(x=>TBW_SCREEN_WARNINGS[kind][x]);
    if(predictive)note=labels.length?'Look for '+labels.join(' and '):'No warning predicted by these rules. Check all amounts and addresses.';
    const scope=!standard?'custom-account':predictive?'selected-warnings':profile?'manual-checklist':'generic';
    return tbwFreeze({expected,labels,note,scope,feeSats:fee.toString(),spendSats:spend.toString(),
        changeSats:change.toString(),selfTransferSats:(spend-summary.paymentSats).toString(),
        lockTime:spec.lockTime,inputCount:spec.inputs.length,outputCount:spec.outputs.length});
}
function tbwDeviceCase(type) {
    const fees={below:2499,at:2500,above:2501,krux:1000,change:300,self:300,inputs:300,nearIndex:300,farIndex:300,nearKrux:300,farKrux:300};
    if(!Object.hasOwn(fees,type))throw new RangeError('Choose a supported screen check.');
    const form=jv([], 'small');
    form.inputs=[form.inputs[0]];form.inputs[0].pathSuffix.value='0h/0/17';
    form.outputs=[{id:Cv++,amount:Sv('10000'),dest:Sv(type==='self'?mp(0,0,18):om())}];
    form.inputs[0].amount.value=String(10000+fees[type]);
    const changeIndex={nearIndex:10017,farIndex:10018,nearKrux:1017,farKrux:1018}[type];
    if(type==='inputs'||type==='change'||changeIndex){
        form.outputs.push({id:Cv++,amount:Sv('20000'),dest:Sv(mp(0,1,changeIndex||18))});
        if(type==='inputs'){
            const other=Ov();other.pathSuffix.value='0h/0/19';other.amount.value='20000';form.inputs.push(other);
        } else form.inputs[0].amount.value='30300';
    }
    form.lockTime=Sv('0');form.scenario='custom';
    return form;
}
