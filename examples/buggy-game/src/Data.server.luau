-- Deliberately broken example. Do not copy this code into a game.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local store = DataStoreService:GetDataStore("Coins")

Players.PlayerAdded:Connect(function(player)
	local coins = store:GetAsync(player.UserId)
	player.leaderstats.Coins.Value = coins or 0
end)

-- This one is protected, so it is not reported.
Players.PlayerRemoving:Connect(function(player)
	pcall(function()
		store:SetAsync(player.UserId, player.leaderstats.Coins.Value)
	end)
end)
